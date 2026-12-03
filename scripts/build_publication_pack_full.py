#!/usr/bin/env python3
"""Build reports/pub/publication_pack from recorded files. No estimates."""
from __future__ import annotations

import json
import shutil
import statistics
import subprocess
from collections import Counter
from pathlib import Path

ROOT = Path(r"D:\projects\gecx-optimizer")
OUT = ROOT / "reports" / "pub" / "publication_pack"
PUB = ROOT / "reports" / "pub"
FIELDS = ("intent", "outcome", "next_step", "sentiment", "disposition_code")
HELD_OUT = (
    "telehealth_setup",
    "prior_auth_needed",
    "insurance_not_applied",
    "referral_denied",
    "preauth_status",
)


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def load_jsonl(path: Path) -> list[dict]:
    rows = []
    if not path.exists():
        return rows
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            rows.append(json.loads(line))
    return rows


def rel(path: Path) -> str:
    try:
        return str(path.relative_to(ROOT)).replace("\\", "/")
    except ValueError:
        return str(path)


def fmt(x, digits=4):
    if x is None:
        return "UNKNOWN"
    if isinstance(x, float):
        return f"{x:.{digits}f}"
    return str(x)


def field_metrics(score: dict) -> dict:
    out = {}
    fields = score.get("fields") or {}
    boot = score.get("bootstrap_95") or {}
    for name in FIELDS:
        block = fields.get(name) or {}
        b = boot.get(name) or {}
        acc_ci = b.get("accuracy") or {}
        f1_ci = b.get("macro_f1") or {}
        out[name] = {
            "accuracy": block.get("accuracy"),
            "macro_f1": block.get("macro_f1"),
            "n": block.get("n"),
            "acc_lo": acc_ci.get("lo"),
            "acc_hi": acc_ci.get("hi"),
            "f1_lo": f1_ci.get("lo"),
            "f1_hi": f1_ci.get("hi"),
        }
    return out


def gold_label(row: dict) -> dict:
    for msg in row.get("messages") or []:
        if msg.get("role") == "assistant":
            try:
                return json.loads(msg["content"])
            except json.JSONDecodeError:
                return {}
    return {}


def pred_label(row: dict) -> dict | None:
    if row.get("invalid") is True:
        return None
    pred = row.get("prediction")
    if isinstance(pred, dict):
        return pred
    if isinstance(pred, str):
        try:
            return json.loads(pred)
        except json.JSONDecodeError:
            return None
    return None


def transcript_turns(user_text: str) -> list[str]:
    turns = []
    for line in user_text.splitlines():
        if line.startswith("Agent:") or line.startswith("Caller:"):
            turns.append(line)
    return turns


def user_text(row: dict) -> str:
    for msg in row.get("messages") or []:
        if msg.get("role") == "user":
            return msg.get("content") or ""
    return ""


def count_map(rows, key_fn) -> dict:
    c = Counter()
    for row in rows:
        c[str(key_fn(row))] += 1
    return dict(c)


def per_label(gold_rows, pred_by_id, field: str, clear_only: bool = False) -> list[dict]:
    labels = []
    pairs = []
    for g in gold_rows:
        gl = gold_label(g)
        if clear_only and not bool(gl.get("next_step_clear")):
            continue
        truth = gl.get(field)
        pr = pred_label(pred_by_id.get(g["id"]) or {})
        pred = None if pr is None else pr.get(field)
        pairs.append((truth, pred))
        if truth not in labels:
            labels.append(truth)
    for _t, p in pairs:
        if p not in labels and p is not None:
            labels.append(p)
    rows = []
    for lab in labels:
        support = sum(1 for t, _p in pairs if t == lab)
        tp = sum(1 for t, p in pairs if t == lab and p == lab)
        pred_n = sum(1 for _t, p in pairs if p == lab)
        prec = (tp / pred_n) if pred_n else 0.0
        rec = (tp / support) if support else 0.0
        f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) else 0.0
        rows.append(
            {
                "label": lab,
                "support": support,
                "predicted": pred_n,
                "tp": tp,
                "precision": prec,
                "recall": rec,
                "f1": f1,
            }
        )
    return rows


def confusion(gold_rows, pred_by_id, field: str) -> Counter:
    c = Counter()
    for g in gold_rows:
        gl = gold_label(g).get(field)
        pr = pred_label(pred_by_id.get(g["id"]) or {})
        pv = None if pr is None else pr.get(field)
        c[(str(gl), str(pv))] += 1
    return c


def contains_token(line: str, token: str) -> bool:
    start = 0
    while True:
        i = line.find(token, start)
        if i < 0:
            return False
        before = line[i - 1] if i else " "
        after_i = i + len(token)
        after = line[after_i] if after_i < len(line) else " "
        if (not before.isalnum()) and (not after.isalnum()):
            return True
        start = i + 1


def redact_secret(line: str) -> str:
    if "=" in line:
        key, _val = line.split("=", 1)
        upper = key.upper()
        if "API_KEY" in upper or "TOKEN" in upper or "SECRET" in upper:
            return key + "=[REDACTED]"
    for marker in ("sk-", "ghp_", "gho_", "AIza", "AKIA"):
        i = 0
        while True:
            j = line.find(marker, i)
            if j < 0:
                break
            before = line[j - 1] if j else " "
            if not before.isalnum():
                return line[: j + len(marker)] + "[REDACTED]"
            i = j + 1
    return line


def email_in_line(line: str) -> bool:
    start = 0
    while True:
        i = line.find("@", start)
        if i < 0:
            return False
        if i == 0:
            start = 1
            continue
        j = i - 1
        while j >= 0 and (line[j].isalnum() or line[j] in "._+-"):
            j -= 1
        local = line[j + 1 : i]
        k = i + 1
        while k < len(line) and (line[k].isalnum() or line[k] in ".-"):
            k += 1
        domain = line[i + 1 : k]
        if local and "." in domain and " " not in domain:
            return True
        start = i + 1


def extracted_email(line: str) -> str | None:
    start = 0
    while True:
        i = line.find("@", start)
        if i < 0:
            return None
        if i == 0:
            start = 1
            continue
        j = i - 1
        while j >= 0 and (line[j].isalnum() or line[j] in "._+-"):
            j -= 1
        local = line[j + 1 : i]
        k = i + 1
        while k < len(line) and (line[k].isalnum() or line[k] in ".-"):
            k += 1
        domain = line[i + 1 : k]
        if local and "." in domain:
            return local + "@" + domain
        start = i + 1


def credential_assignment(path: Path, line: str) -> str | None:
    raw = line.strip()
    if raw.startswith("#"):
        return None
    if raw.startswith("export "):
        raw = raw[len("export ") :]
    if "=" not in raw:
        return None
    left, right = raw.split("=", 1)
    ident = left.strip().strip("\"'")
    if not ident or " " in ident:
        return None
    value = right.strip()
    if not value:
        return None
    upper = ident.upper()
    is_secret_name = upper.endswith("API_KEY") or upper.endswith("_SECRET") or upper.endswith("ACCESS_TOKEN")
    if path.name == ".env" and is_secret_name:
        return ident + "=[REDACTED]"
    if not is_secret_name:
        return None
    if value.startswith(("'", '"', "f'", 'f"', "b'")) and len(value) > 8:
        return ident + "=[REDACTED]"
    return None


def agent_name_from_clean(record: dict) -> str | None:
    turns = record.get("transcript_clean") or []
    if not isinstance(turns, list):
        return None
    first = None
    for turn in turns:
        if isinstance(turn, dict) and turn.get("speaker") == "agent":
            first = turn.get("text") or ""
            break
    if not first:
        return None
    marker = "this is "
    idx = first.lower().find(marker)
    if idx < 0:
        return None
    token = first[idx + len(marker) :].split(" ")[0]
    name = token.replace(",", "").replace(".", "")
    return name or None


def pro_novel_cache() -> dict:
    folder = PUB / "cache" / "gemini-3.1-pro-preview" / "zero_shot" / "test_novel"
    none_n = 0
    n429 = 0
    other = 0
    if not folder.exists():
        return {"folder_exists": False}
    for path in folder.glob("*.json"):
        obj = json.loads(path.read_text(encoding="utf-8"))
        err = obj.get("error")
        if err is None:
            none_n += 1
        elif "429" in str(err):
            n429 += 1
        else:
            other += 1
    return {
        "folder": rel(folder),
        "json_files": none_n + n429 + other,
        "error_null": none_n,
        "http_429": n429,
        "other_errors": other,
        "gold_n": 205,
        "scored": False,
    }


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    tok = None
    tok_path = Path(r"D:\projects\gecx-ccen-data\qwen-tokenizer\tokenizer.json")
    if tok_path.exists():
        try:
            from tokenizers import Tokenizer

            tok = Tokenizer.from_file(str(tok_path))
        except ImportError:
            tok = None

    score_specs = [
        ("Run 0 untuned", "test_iid", ROOT / "reports" / "run0_baseline_test_iid_score.json"),
        ("Run 0 untuned", "test_novel", ROOT / "reports" / "run0_baseline_test_novel_score.json"),
        ("v4 seed 3407 bf16", "test_iid", PUB / "scores" / "runB_seed3407_test_iid_score.json"),
        ("v4 seed 3407 bf16", "test_novel", PUB / "scores" / "runB_seed3407_test_novel_score.json"),
        ("v4 seed 4242 bf16", "test_iid", PUB / "scores" / "runB_seed4242_test_iid_score.json"),
        ("v4 seed 4242 bf16", "test_novel", PUB / "scores" / "runB_seed4242_test_novel_score.json"),
        ("v4 seed 7777 bf16", "test_iid", PUB / "scores" / "runB_seed7777_test_iid_score.json"),
        ("v4 seed 7777 bf16", "test_novel", PUB / "scores" / "runB_seed7777_test_novel_score.json"),
        ("Q8_0", "test_iid", ROOT / "reports" / "runC_q8_0_test_iid_score.json"),
        ("Q8_0", "test_novel", ROOT / "reports" / "runC_q8_0_test_novel_score.json"),
        ("Q4_K_M", "test_iid", ROOT / "reports" / "runC_q4_k_m_test_iid_score.json"),
        ("ablation v1 seed 3407", "test_iid", PUB / "scores" / "ablation_v1_seed3407_test_iid_score.json"),
        ("ablation v1 seed 3407", "test_novel", PUB / "scores" / "ablation_v1_seed3407_test_novel_score.json"),
        ("ablation v1 seed 4242", "test_iid", PUB / "scores" / "ablation_v1_seed4242_test_iid_score.json"),
        ("ablation v1 seed 4242", "test_novel", PUB / "scores" / "ablation_v1_seed4242_test_novel_score.json"),
        ("ablation v1 seed 7777", "test_iid", PUB / "scores" / "ablation_v1_seed7777_test_iid_score.json"),
        ("ablation v1 seed 7777", "test_novel", PUB / "scores" / "ablation_v1_seed7777_test_novel_score.json"),
    ]
    for path in sorted((PUB / "scores").glob("gemini_*_score.json")):
        stem = path.name[: -len("_score.json")]
        if stem.endswith("_test_iid"):
            score_specs.append((stem[: -len("_test_iid")], "test_iid", path))
        elif stem.endswith("_test_novel"):
            score_specs.append((stem[: -len("_test_novel")], "test_novel", path))

    results_models = []
    for name, split, path in score_specs:
        if not path.exists():
            results_models.append({"name": name, "split": split, "source": rel(path), "missing": True, "metrics": {}})
            continue
        score = load_json(path)
        results_models.append(
            {
                "name": name,
                "split": split,
                "source": rel(path),
                "missing": False,
                "n_gold": score.get("n_gold"),
                "invalid_json": score.get("invalid_json"),
                "missing_predictions": score.get("missing_predictions"),
                "c2_full": score.get("summary_c2_full"),
                "metrics": field_metrics(score),
            }
        )

    def seed_stats(split: str, field: str) -> dict:
        accs = []
        f1s = []
        sources = []
        for seed in (3407, 4242, 7777):
            path = PUB / "scores" / f"runB_seed{seed}_{split}_score.json"
            score = load_json(path)
            fm = (score.get("fields") or {})[field]
            accs.append(fm["accuracy"])
            f1s.append(fm["macro_f1"])
            sources.append(rel(path))
        return {
            "acc_mean": statistics.mean(accs),
            "acc_std": statistics.stdev(accs),
            "f1_mean": statistics.mean(f1s),
            "f1_std": statistics.stdev(f1s),
            "values_acc": accs,
            "values_f1": f1s,
            "sources": sources,
            "std_kind": "sample stdev (n-1) from the three score files",
        }

    seed_summary = {split: {field: seed_stats(split, field) for field in FIELDS} for split in ("test_iid", "test_novel")}

    splits = {}
    for split in ("train", "val", "test_iid", "test_novel"):
        rows = load_jsonl(ROOT / "data" / "sft" / f"{split}.jsonl")
        golds = [gold_label(r) for r in rows]
        turn_counts = []
        tok_counts = []
        for r in rows:
            text = user_text(r)
            turn_counts.append(len(transcript_turns(text)))
            if tok is not None:
                tok_counts.append(len(tok.encode(text).ids))
        splits[split] = {
            "n": len(rows),
            "source": f"data/sft/{split}.jsonl",
            "intent": count_map(golds, lambda g: g.get("intent")),
            "outcome": count_map(golds, lambda g: g.get("outcome")),
            "next_step": count_map(golds, lambda g: g.get("next_step")),
            "sentiment": count_map(golds, lambda g: g.get("sentiment")),
            "next_step_clear": count_map(golds, lambda g: g.get("next_step_clear")),
            "turns_mean": statistics.mean(turn_counts) if turn_counts else None,
            "turns_median": statistics.median(turn_counts) if turn_counts else None,
            "tokens_mean": statistics.mean(tok_counts) if tok_counts else None,
            "tokens_median": statistics.median(tok_counts) if tok_counts else None,
            "token_method": (
                "tokenizers.Tokenizer.from_file of D:/projects/gecx-ccen-data/qwen-tokenizer/tokenizer.json (Qwen/Qwen3.5-4B tokenizer.json); encode of the user message"
                if tok is not None
                else None
            ),
        }

    stable_rows = load_jsonl(ROOT / "reports" / "gecx_stable_v4_2.jsonl")
    stable_by_id = {r["id"]: r for r in stable_rows}
    check_counts = Counter()
    field_counts = Counter()
    gen_models = Counter()
    val_models = Counter()
    prompt_versions = Counter()
    templates = set()
    clinics = Counter()
    payers = Counter()
    agent_names = Counter()
    agent_missing = 0
    for r in stable_rows:
        meta = r.get("meta") or {}
        gen_models[str(meta.get("generator_model"))] += 1
        val_models[str(meta.get("validator_model"))] += 1
        prompt_versions[str(meta.get("prompt_version"))] += 1
        if meta.get("template_id"):
            templates.add(meta.get("template_id"))
        for ch in meta.get("audit_changes") or []:
            if isinstance(ch, dict):
                check_counts[str(ch.get("check_id"))] += 1
                field_counts[str(ch.get("field"))] += 1
        cons = (r.get("scenario") or {}).get("constraints") or {}
        if isinstance(cons, dict):
            clinics[str(cons.get("clinic"))] += 1
            payers[str(cons.get("payer"))] += 1
        name = agent_name_from_clean(r)
        if name:
            agent_names[name] += 1
        else:
            agent_missing += 1
    agent_total = sum(agent_names.values())
    agent_share = [
        {"name": n, "n": c, "share_of_named": (c / agent_total) if agent_total else None}
        for n, c in agent_names.most_common()
    ]

    sub_by_split = {}
    for split, block in splits.items():
        ids = [r["id"] for r in load_jsonl(ROOT / "data" / "sft" / f"{split}.jsonl")]
        joined = [stable_by_id[i] for i in ids if i in stable_by_id]
        block["stable_joined"] = len(joined)
        block["stable_missing"] = len(ids) - len(joined)
        scenarios = [(r.get("scenario") or {}) for r in joined]
        metas = [(r.get("meta") or {}) for r in joined]
        block["difficulty"] = count_map(scenarios, lambda s: s.get("difficulty"))
        block["caller_role"] = count_map(scenarios, lambda s: s.get("caller_role"))
        block["noise_level"] = count_map(metas, lambda m: m.get("noise_level"))
        sub_by_split[split] = count_map(scenarios, lambda s: s.get("sub_intent"))

    q_rows = load_jsonl(ROOT / "reports" / "gecx_quarantine_v4_2.jsonl")
    q_reasons = Counter()
    for r in q_rows:
        meta = r.get("meta") or {}
        reason = meta.get("drop_reason") or meta.get("quarantine_reason") or r.get("drop_reason")
        q_reasons[str(reason)] += 1

    q8_detail = {}
    for split in ("test_iid", "test_novel"):
        gold = load_jsonl(ROOT / "data" / "sft" / f"{split}.jsonl")
        preds = {r["id"]: r for r in load_jsonl(ROOT / "reports" / f"runC_q8_0_{split}_preds.jsonl")}
        q8_detail[split] = {
            "next_step": per_label(gold, preds, "next_step"),
            "next_step_clear_only": per_label(gold, preds, "next_step", clear_only=True),
            "sentiment_confusion": [
                {"gold": a, "pred": b, "n": n} for (a, b), n in confusion(gold, preds, "sentiment").most_common()
            ],
            "next_step_off_diagonal": [
                {"gold": a, "pred": b, "n": n}
                for (a, b), n in confusion(gold, preds, "next_step").most_common()
                if a != b
            ],
            "sources": [f"data/sft/{split}.jsonl", f"reports/runC_q8_0_{split}_preds.jsonl"],
        }
        held = [row for row in q8_detail[split]["next_step"] if row["label"] == "resubmit_claim_to_insurance"]
        q8_detail[split]["resubmit_claim_to_insurance"] = held[0] if held else None

    gem_name = "gemini-3.7-flash"
    gem_setting = "zero_shot"
    buckets = {"ours_right": [], "gemini_right": [], "both_wrong": []}
    for split in ("test_iid", "test_novel"):
        gold = load_jsonl(ROOT / "data" / "sft" / f"{split}.jsonl")
        q8 = {r["id"]: r for r in load_jsonl(ROOT / "reports" / f"runC_q8_0_{split}_preds.jsonl")}
        gp = PUB / "preds" / f"gemini_{gem_name}_{gem_setting}_{split}_preds.jsonl"
        gem = {r["id"]: r for r in load_jsonl(gp)}
        for g in gold:
            gl = gold_label(g)
            qlab = pred_label(q8.get(g["id"]) or {})
            glab = pred_label(gem.get(g["id"]) or {})
            if qlab is None or glab is None:
                continue
            truth = gl.get("next_step")
            ours_ok = qlab.get("next_step") == truth
            gem_ok = glab.get("next_step") == truth
            if ours_ok and not gem_ok:
                key = "ours_right"
            elif gem_ok and not ours_ok:
                key = "gemini_right"
            elif (not ours_ok) and (not gem_ok):
                key = "both_wrong"
            else:
                continue
            buckets[key].append(
                {
                    "id": g["id"],
                    "split": split,
                    "field": "next_step",
                    "gold": truth,
                    "ours_q8": qlab.get("next_step"),
                    "gemini": glab.get("next_step"),
                    "gemini_model": f"{gem_name}/{gem_setting}",
                    "excerpt": transcript_turns(user_text(g))[:10],
                    "reason": (
                        f"On next_step, gold is {truth}; Q8_0 predicted {qlab.get('next_step')}; "
                        f"{gem_name}/{gem_setting} predicted {glab.get('next_step')}."
                    ),
                    "selection": "first disagreements in test_iid then test_novel file order",
                }
            )
    picked = {
        "ours_right_gemini_wrong": buckets["ours_right"][:4],
        "gemini_right_ours_wrong": buckets["gemini_right"][:4],
        "both_wrong": buckets["both_wrong"][:2],
    }

    difficulty_examples = []
    seen_diff = set()
    for split in ("train", "val", "test_iid", "test_novel"):
        for row in load_jsonl(ROOT / "data" / "sft" / f"{split}.jsonl"):
            st = stable_by_id.get(row["id"])
            if not st:
                continue
            diff = (st.get("scenario") or {}).get("difficulty")
            if diff in seen_diff or diff is None:
                continue
            seen_diff.add(diff)
            gl = gold_label(row)
            difficulty_examples.append(
                {
                    "id": row["id"],
                    "split": split,
                    "difficulty": diff,
                    "excerpt_turns": transcript_turns(user_text(row))[:10],
                    "gold": {
                        "intent": gl.get("intent"),
                        "outcome": gl.get("outcome"),
                        "next_step": gl.get("next_step"),
                        "next_step_clear": gl.get("next_step_clear"),
                        "sentiment": gl.get("sentiment"),
                        "disposition_code": gl.get("disposition_code"),
                        "summary": gl.get("summary"),
                    },
                    "source_transcript": f"data/sft/{split}.jsonl",
                    "source_difficulty": "reports/gecx_stable_v4_2.jsonl scenario.difficulty",
                }
            )

    cache = pro_novel_cache()
    system_prompt = (ROOT / "data" / "sft" / "system_prompt.txt").read_text(encoding="utf-8")
    template = (ROOT / "train" / "chat_template.jinja").read_text(encoding="utf-8")
    rendered = (ROOT / "train" / "rendered_samples.txt").read_text(encoding="utf-8")
    cut = rendered.find("===== SAMPLE 2")
    first_sample = rendered[:cut].strip() if cut > 0 else rendered
    lock_versions = {}
    lock = ROOT / "train" / "requirements-cuda.lock.txt"
    wanted = {
        "torch",
        "transformers",
        "unsloth",
        "unsloth_zoo",
        "peft",
        "trl",
        "datasets",
        "flash-linear-attention",
    }
    if lock.exists():
        for line in lock.read_text(encoding="utf-8").splitlines():
            if "==" not in line or line.startswith("#"):
                continue
            name, ver = line.split("==", 1)
            if name.strip() in wanted:
                lock_versions[name.strip()] = ver.strip()

    sig_text = (PUB / "significance_q8_vs_gemini.md").read_text(encoding="utf-8")
    claims_at = sig_text.find("Allowed ")
    claims_end = sig_text.find("## Artifacts")
    allowed_claims = sig_text[claims_at:claims_end].strip() if claims_at >= 0 and claims_end > claims_at else "UNKNOWN"

    # name scan
    needles_fold = ("Miratech", "Hartford HealthCare", "Hartford")
    needles_token = ("HHC", "client")
    skip_dirs = {".git", "node_modules", "__pycache__", ".venv", "venv", "publication_pack"}
    hits = []
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        if any(part in skip_dirs for part in path.parts):
            continue
        if path.suffix.lower() in {".gguf", ".bin", ".pt", ".png", ".jpg", ".webp", ".zip", ".pyc"}:
            continue
        if path.name in {"build_publication_pack_full.py", "build_publication_pack.py"}:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for lineno, line in enumerate(text.splitlines(), start=1):
            folded = line.casefold()
            for needle in needles_fold:
                if needle.casefold() in folded:
                    hits.append({"file": rel(path), "line": lineno, "needle": needle, "text": redact_secret(line.strip()[:240])})
            for needle in needles_token:
                if contains_token(line, needle):
                    hits.append({"file": rel(path), "line": lineno, "needle": needle, "text": redact_secret(line.strip()[:240])})
            if email_in_line(line):
                addr = extracted_email(line)
                hits.append({"file": rel(path), "line": lineno, "needle": "email-shaped", "text": addr or "email present"})
            if credential_assignment(path, line):
                hits.append({"file": rel(path), "line": lineno, "needle": "credential-shaped", "text": credential_assignment(path, line)})
            for marker in ("sk-", "ghp_", "gho_", "AIza", "AKIA"):
                idx = 0
                found = False
                while True:
                    j = line.find(marker, idx)
                    if j < 0:
                        break
                    before = line[j - 1] if j else " "
                    if not before.isalnum():
                        found = True
                        break
                    idx = j + 1
                if found:
                    hits.append({"file": rel(path), "line": lineno, "needle": "credential-shaped", "text": redact_secret(line.strip()[:240])})
    log = subprocess.run(
        ["git", "-C", str(ROOT), "log", "--all", "--pretty=format:%H%x09%s"],
        capture_output=True,
        text=True,
        check=False,
    )
    git_hits = []
    if log.returncode == 0:
        for row in log.stdout.splitlines():
            for needle in needles_fold + needles_token:
                if needle.casefold() in row.casefold():
                    git_hits.append({"needle": needle, "commit_line": row[:300]})
    temp_repos = []
    gh = Path(r"D:\projects\gecx-ccen-data\gh-cli\bin\gh.exe")
    if gh.exists():
        listed = subprocess.run(
            [str(gh), "repo", "list", "NikhilKodilkar", "--limit", "100", "--json", "name,url,visibility"],
            capture_output=True,
            text=True,
            check=False,
        )
        if listed.returncode == 0 and listed.stdout.strip():
            for repo in json.loads(listed.stdout):
                name = repo.get("name") or ""
                if name.startswith("gecx-") and name.endswith("-temp"):
                    temp_repos.append(repo)

    env = {
        "base_model_hf_repo_in_config": "Qwen/Qwen3.5-4B",
        "model_revision": None,
        "revision_note": "train/default_run_config.json model_revision is null. Checkpoint run_config.json is not in this repo.",
        "training_summary_name": "unsloth/Qwen3.5-4B",
        "training_summary_source": "reports/training_summary.md",
        "parameter_count": "UNKNOWN",
        "base_licence": "UNKNOWN",
        "lockfile_versions": lock_versions,
        "lockfile": "train/requirements-cuda.lock.txt",
        "causal_conv1d_first_test_only": "causal-conv1d==1.7.0+cu.13.2.torch.2.14",
        "causal_conv1d_source": "train/STATUS.md",
        "llama_cpp_commit": "UNKNOWN",
        "python_final_train": "UNKNOWN",
        "gpu": "RTX 4090, memory_total_mib 24564",
        "gpu_source": "reports/pub/bench_q8_llamacpp.json",
        "driver": "UNKNOWN",
        "os_wsl": "WSL2 named in reports/GECX_ALL_RUNS_AND_OUTCOMES.md; exact version UNKNOWN",
        "lora": load_json(ROOT / "train" / "default_run_config.json")["lora"],
        "trainable_params_first_test": "32.5M",
        "trainable_params_source": "train/STATUS.md",
        "trainable_percent": "UNKNOWN",
        "train_defaults": load_json(ROOT / "train" / "default_run_config.json")["train"],
        "winner": load_json(ROOT / "reports" / "runB_winner.json"),
        "weight_decay": "UNKNOWN",
        "wall_clock_per_final_run": "UNKNOWN",
        "optimizer_steps_completed": "UNKNOWN",
        "tokens_seen_in_training": "UNKNOWN",
        "peak_vram_train": "≈ 9.1 GB (approximation is in the source)",
        "peak_vram_train_source": "reports/training_summary.md",
        "peak_vram_q8_eval_mib": 11871.0,
        "decode": load_json(ROOT / "train" / "default_run_config.json")["decode"],
        "gemini_temperature": 0.0,
        "gemini_pro_thinking_budget": 128,
        "system_prompt": system_prompt,
        "chat_template": template,
        "rendered_training_example": first_sample,
        "gguf": load_json(ROOT / "reports" / "runC_exports.json"),
        "gguf_bytes": {"q8_0": 4610577344, "q4_k_m": 2741242144},
        "gguf_bytes_source": "reports/GECX_FINETUNE_VS_BASELINE_FINDINGS.md and reports/runC_selection.json",
        "ship": "q8_0",
        "ship_source": "reports/runC_selection.json",
    }
    results = {
        "pro_novel_cache": cache,
        "models": results_models,
        "seed_mean_std": seed_summary,
        "q8_detail": q8_detail,
        "splits": splits,
        "audit_changes_by_check_id": dict(check_counts),
        "audit_changes_by_field": dict(field_counts),
        "audit_scope": "meta.audit_changes on reports/gecx_stable_v4_2.jsonl only",
        "generator_models": dict(gen_models),
        "validator_models": dict(val_models),
        "prompt_versions": dict(prompt_versions),
        "template_id_count": len(templates),
        "clinics": dict(clinics),
        "payers": dict(payers),
        "agent_name_share": agent_share,
        "agent_name_missing": agent_missing,
        "stable_n": len(stable_rows),
        "quarantine_v4_2_n": len(q_rows),
        "quarantine_reason_counts": dict(q_reasons),
        "sub_intent_by_split": sub_by_split,
        "fewshot_ids": load_json(PUB / "fewshot_ids.json"),
        "name_scan_hit_count": len(hits),
        "git_message_hits": git_hits,
        "temp_repos": temp_repos,
    }
    (OUT / "results_all.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    (OUT / "env.json").write_text(json.dumps(env, indent=2), encoding="utf-8")
    (OUT / "examples.json").write_text(
        json.dumps(
            {
                "difficulty_examples": difficulty_examples,
                "comparisons": picked,
                "comparison_model": f"{gem_name}/{gem_setting}",
                "comparison_note": "gemini-3.7-flash/zero_shot is complete on both splits. Pro test_novel is not.",
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    (OUT / "name_scan.json").write_text(json.dumps({"hits": hits, "git": git_hits}, indent=2), encoding="utf-8")

    md = []
    a = md.append
    a("# GECX publication pack")
    a("")
    a("Built 2026-11-29 from files in this repo. Every number is copied or counted from a cited file. Missing recordings are **UNKNOWN**. Nothing here is an estimate. Nothing was pushed.")
    a("")
    a("## 0. Final fixes")
    a("")
    a("### Q8_0 on test_novel")
    a("")
    a("Already scored. `reports/runC_q8_0_test_novel_summary.json`: n=205, invalid_count=0, valid_json_rate=1.0, score_exit=0. GGUF path in that file: `/home/nikhil/gecx-training-checkpoints/runC/gguf_q8_0_gguf/Qwen3.5-4B.Q8_0.gguf`. That file is not on this Windows disk, so the run was not repeated.")
    a("")
    q8n = next(e for e in results_models if e["name"] == "Q8_0" and e["split"] == "test_novel")
    a("| Field | Acc | Macro-F1 | Source |")
    a("|---|---:|---:|---|")
    for field in FIELDS:
        fm = q8n["metrics"][field]
        a(f"| {field} | {fmt(fm.get('accuracy'))} | {fmt(fm.get('macro_f1'))} | `reports/runC_q8_0_test_novel_score.json` |")
    a("")
    a("### Gemini Pro")
    a("")
    a("Flagship used: `gemini-3.1-pro-preview` zero-shot, thinkingBudget=128 (`reports/pub/gemini_pro_tier_status.md`). `gemini-2.5-pro` was 404. `gemini-pro-latest` aliases the same backend and the same 250/day quota.")
    a("test_iid (184) is complete: `reports/pub/scores/gemini_gemini-3.1-pro-preview_zero_shot_test_iid_score.json`.")
    a(
        f"test_novel cache recount from `{cache.get('folder')}`: json files {cache.get('json_files')}, error=null {cache.get('error_null')}, HTTP 429 {cache.get('http_429')}, other errors {cache.get('other_errors')}, gold 205. Not scored. A resume was stopped the same day (`reports/pub/gemini_pro_novel_watchdog_status.md`). A probe of HC-0501 earlier the same day was HTTP 429."
    )
    a("")
    a("### Intent errors and the prior-auth rule")
    a("")
    a("Full breakdown: `reports/pub/intent_errors_test_novel_final.md` and `reports/pub/gemini_intent_errors_test_novel.md`. Pro test_novel is incomplete, so it is not a confusion table.")
    a("The system prompt Gemini received contains the rule. Exact line from `data/sft/system_prompt.txt`:")
    a("")
    a("> - D8: Prior authorization for a medication → intent insurance (sub_intent preauth_status).")
    a("")
    a("`scripts/phase1_gemini_eval.py` loads that file on every call. `few_shot+rules` was not run: `reports/pub/gemini_flash_few_shot_rules_status.md` says both rules are already in the prompt.")
    a("")
    a("### Significance")
    a("")
    a("`scripts/significance_q8_vs_gemini.py` was rerun on 2026-11-29 (paired bootstrap n=10000, seed 20261129) and exited 0. Q8_0 covers both splits. Pro zero_shot is included on test_iid only. Output: `reports/pub/significance_q8_vs_gemini.md` (copied here).")
    a("")
    a("## 1. Model and environment")
    a("")
    a("| Item | Value | Source |")
    a("|---|---|---|")
    a("| HF repo in run config | `Qwen/Qwen3.5-4B` | `train/default_run_config.json` |")
    a("| Revision | null in config; checkpoint `run_config.json` is not in the repo | same |")
    a("| Name in training writeup | `unsloth/Qwen3.5-4B` | `reports/training_summary.md` |")
    a("| Parameter count | UNKNOWN | not recorded |")
    a("| Base-model licence | UNKNOWN | not recorded in repo |")
    for pkg, ver in sorted(lock_versions.items()):
        a(f"| {pkg} | `{ver}` | `train/requirements-cuda.lock.txt` |")
    a("| causal-conv1d | `1.7.0+cu.13.2.torch.2.14` on the first-test env only | `train/STATUS.md` |")
    a("| llama.cpp commit | UNKNOWN | not recorded |")
    a("| Python (final train) | UNKNOWN | not recorded |")
    a("| GPU | RTX 4090, memory_total_mib 24564 at Q8 bench | `reports/pub/bench_q8_llamacpp.json` |")
    a("| Driver | UNKNOWN | not recorded |")
    a("| OS | WSL2 named; exact version UNKNOWN | `reports/GECX_ALL_RUNS_AND_OUTCOMES.md` |")
    a("| Train peak VRAM | ≈ 9.1 GB (the approximation mark is in the source) | `reports/training_summary.md` |")
    a("| Q8 eval peak VRAM | 11871 MiB | `reports/pub/bench_q8_llamacpp.json` |")
    a("| LoRA r / alpha / dropout / bias | 16 / 32 / 0 / none | `train/default_run_config.json` |")
    a("| Target modules | q_proj, k_proj, v_proj, o_proj, in_proj_qkv, in_proj_z, in_proj_a, in_proj_b, out_proj, gate_proj, up_proj, down_proj | `train/default_run_config.json` |")
    a("| Trainable params | 32.5M on the first test; percent UNKNOWN; final-run count not separately logged | `train/STATUS.md` |")
    a("| Optimizer | adamw_8bit | `train/run_b_train.py` |")
    a("| Schedule / warmup | cosine / warmup_ratio 0.03 | `train/run_b_train.py` |")
    a("| Weight decay | UNKNOWN | not set in SFTConfig |")
    a("| Epochs | 3 | `train/run_b_pipeline.sh` |")
    a("| Per-device batch / grad accum / effective | 1 / 8 / 8 | `train/run_b_train.py` defaults |")
    a("| max_seq_length | 2048 | `train/default_run_config.json` |")
    a("| Loss masking | train_on_responses_only | `train/run_b_train.py` |")
    a("| Packing | false | `train/run_b_train.py` |")
    a("| Gradient checkpointing | unsloth | `train/default_run_config.json` |")
    a("| Winner LR / seed | 2e-4 / 4242 | `reports/runB_winner.json` |")
    a("| Seeds scored | 3407, 4242, 7777 | `reports/pub/seeds_ci.md` |")
    a("| Wall-clock, completed optimizer steps, tokens seen | UNKNOWN | trainer log not in repo |")
    a("| Decode (ours) | greedy, max_new_tokens 400 | `train/default_run_config.json` |")
    a("| Decode (Gemini) | temperature 0.0; flash thinkingBudget 0; Pro thinkingBudget 128 | `scripts/phase1_gemini_eval.py`, `reports/pub/gemini_pro_tier_status.md` |")
    a("| Q8_0 bytes | 4610577344 | `reports/GECX_FINETUNE_VS_BASELINE_FINDINGS.md` |")
    a("| Q4_K_M bytes | 2741242144 | `reports/runC_selection.json` |")
    a("| Ships | Q8_0 | `reports/runC_selection.json` |")
    a("")
    a("Full system prompt, frozen chat template, and one rendered training example (nothing redacted) are in `env.json`.")
    a("")
    a("### System prompt")
    a("")
    a("```")
    a(system_prompt.rstrip())
    a("```")
    a("")
    a("Source: `data/sft/system_prompt.txt`.")
    a("")
    a("## 2. Data pipeline")
    a("")
    a("Generator, validator, and prompt-version counts are from `reports/gecx_stable_v4_2.jsonl` `meta` (records still in v4.2).")
    a("")
    a("| generator_model | n |")
    a("|---|---:|")
    for k, v in gen_models.most_common():
        a(f"| `{k}` | {v} |")
    a("")
    a("| validator_model | n |")
    a("|---|---:|")
    for k, v in val_models.most_common():
        a(f"| `{k}` | {v} |")
    a("")
    a("| prompt_version | n |")
    a("|---|---:|")
    for k, v in prompt_versions.most_common():
        a(f"| `{k}` | {v} |")
    a("")
    a("Early pipeline settings, from `data/export/README_gecx_dataset_2071.md` (not re-measured): generator and summarizer `accounts/fireworks/models/deepseek-v4p1-flash` at temperature 0.9 and 0.3; blind validator `accounts/fireworks/models/gpt-oss-120b` at temperature 0.0; prompt version `gen-v1.3`; scenario seed 42.")
    a("Kimi blind re-read model id in `reports/README_gecx_stable_1782.md`: `kimi-k3p1-pro`. Temperature for that pass: UNKNOWN.")
    a("")
    a("| Statement | Source |")
    a("|---|---|")
    a("| 2,071 unique accepted IDs | `data/export/README_gecx_dataset_2071.md` |")
    a("| 1,782 consensus-stable; 289 quarantined and not in that file | `reports/README_gecx_stable_1782.md` |")
    a("| v4 stable 1,935 after R1 + REVIEW promotions (+10); D10 removed 98 appointment-drift calls from stable | `reports/GECX_FINAL_v4_WRITEUP.md` |")
    a("| v4 quarantine table: 125 still quarantined, all drop_reason D10 | same |")
    a("| v4.1 stable recorded as 1,941 | same |")
    a(f"| v4.2 stable lines: {len(stable_rows)} | `reports/gecx_stable_v4_2.jsonl` |")
    a(f"| v4.2 quarantine lines: {len(q_rows)} | `reports/gecx_quarantine_v4_2.jsonl` |")
    a("| SFT export train 1302, val 192, test_iid 184, test_novel 205, unassigned_held_out_excluded 58 | `data/sft/export_report.json` |")
    a("")
    a("Scenarios sampled, generated, and failed-after-retries counts are UNKNOWN as a single funnel. The README describes the rule (keep only if both validators pass) and does not give those three integers.")
    a("")
    a("Quarantine reason field on v4.2 quarantine lines:")
    a("")
    a("| reason | n |")
    a("|---|---:|")
    for k, v in q_reasons.most_common():
        a(f"| `{k}` | {v} |")
    a("")
    a("Audit changes still attached to v4.2 stable records:")
    a("")
    a("| check_id | n |")
    a("|---|---:|")
    for k, v in check_counts.most_common():
        a(f"| `{k}` | {v} |")
    a("")
    a("| field | n |")
    a("|---|---:|")
    for k, v in field_counts.most_common():
        a(f"| `{k}` | {v} |")
    a("")
    a("Changes that lived only on records later dropped are not in this table.")
    a("")
    a(f"Distinct template_id in v4.2 stable: {len(templates)}.")
    a("Clinic pool in `gen/lib/factTemplates.ts`: 8 names. Payer pool in the same file: 6 names. Counts below are `scenario.constraints` on v4.2 stable.")
    a("")
    a("| clinic | n |")
    a("|---|---:|")
    for k, v in clinics.most_common():
        a(f"| {k} | {v} |")
    a("")
    a("| payer | n |")
    a("|---|---:|")
    for k, v in payers.most_common():
        a(f"| {k} | {v} |")
    a("")
    a(f"Agent names: first `transcript_clean` agent turn, token after `this is `, comma and period removed (same heuristic as `gen/qa_report.ts`). Named {agent_total}, missing {agent_missing}, distinct {len(agent_names)}. Share is n / named.")
    a("")
    a("| agent name | n | share of named |")
    a("|---|---:|---:|")
    for row in agent_share[:30]:
        a(f"| {row['name']} | {row['n']} | {fmt(row['share_of_named'])} |")
    if len(agent_share) > 30:
        a("")
        a(f"Remaining names are in `results_all.json` (`agent_name_share`, {len(agent_share)} names).")
    a("")
    a("### v4.2 split distributions")
    a("")
    a("Labels are the assistant JSON in `data/sft/<split>.jsonl`. difficulty, caller_role, and noise_level are joined from v4.2 stable. Turns are lines starting with `Agent:` or `Caller:`. Tokens, when present, are the Qwen tokenizer count of the user message, not a logged training counter.")
    a("")
    for split, block in splits.items():
        a(f"#### {split} (n={block['n']}, stable joined {block['stable_joined']}, missing {block['stable_missing']})")
        a("")
        a(f"Turns mean {fmt(block['turns_mean'])} median {fmt(block['turns_median'])}. Tokens mean {fmt(block['tokens_mean'])} median {fmt(block['tokens_median'])}.")
        a("")
        for key in ("intent", "outcome", "next_step", "sentiment", "next_step_clear", "difficulty", "caller_role", "noise_level"):
            a("- **" + key + ":** " + ", ".join(f"{aa}={bb}" for aa, bb in sorted((block.get(key) or {}).items(), key=lambda kv: (-kv[1], str(kv[0])))))
        a("")
    a("### Label definitions")
    a("")
    a("Copied from `taxonomy.yaml`.")
    a("")
    tax = (ROOT / "taxonomy.yaml").read_text(encoding="utf-8")
    start = tax.find("outcome_definitions:")
    end = tax.find("difficulties:")
    a("```")
    a(tax[start:end].rstrip())
    a("```")
    a("")
    a("R1, from `prompts/label_guide_v3.md`: an agent asking for one specific missing detail in the final agent turn is a complete call and the canonical `clarify_with_patient` case. Do not mark `call_quality_ok` false for that reason alone.")
    a("")
    a("### test_novel design")
    a("")
    a("Held-out sub-intents named in `taxonomy.yaml`: " + ", ".join(HELD_OUT) + ".")
    a("`data/export/README_gecx_dataset_2071.md`: no template in more than one split; held-out sub-intents only in test_novel (cap 200) or unassigned_held_out. Leakage stop-flag later: NO (`reports/pub/test_novel_check.md`). That file's Q8 section says preds were missing; the preds now exist and section 3 uses them.")
    a("")
    a("Sub-intent counts on SFT ids joined to v4.2:")
    a("")
    for split, counter in sub_by_split.items():
        a("- **" + split + ":** " + ", ".join(f"{aa}={bb}" for aa, bb in sorted(counter.items(), key=lambda kv: (-kv[1], str(kv[0])))))
    a("")
    a("One example per difficulty value that appears is in `examples.json` (`difficulty_examples`). There are more than three difficulty values in `taxonomy.yaml`, so the file has one record per value rather than an arbitrary three.")
    a("")
    a("## 3. Results")
    a("")
    a("Accuracy and macro-F1 are the `fields` objects. Intervals are `bootstrap_95` when that object exists.")
    a("")
    a("| Model | Split | Field | Acc | Acc 95% CI | Macro-F1 | F1 95% CI | n | Source |")
    a("|---|---|---|---:|---|---:|---|---:|---|")
    for e in results_models:
        if e.get("missing"):
            a(f"| {e['name']} | {e['split']} | (file missing) | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | `{e['source']}` |")
            continue
        for field in FIELDS:
            fm = e["metrics"][field]
            acc = fmt(fm.get("accuracy"))
            f1 = fmt(fm.get("macro_f1"))
            ci_a = "UNKNOWN" if fm.get("acc_lo") is None else f"[{fmt(fm.get('acc_lo'))}, {fmt(fm.get('acc_hi'))}]"
            ci_f = "UNKNOWN" if fm.get("f1_lo") is None else f"[{fmt(fm.get('f1_lo'))}, {fmt(fm.get('f1_hi'))}]"
            a(f"| {e['name']} | {e['split']} | {field} | {acc} | {ci_a} | {f1} | {ci_f} | {fm.get('n')} | `{e['source']}` |")
    a("")
    a("### 3-seed mean and sample standard deviation")
    a("")
    a("`statistics.mean` and `statistics.stdev` (n-1) on the three score files. `reports/pub/seeds_ci.md` is the published writeup of the same scores.")
    a("")
    a("| Split | Field | acc mean | acc std | F1 mean | F1 std |")
    a("|---|---|---:|---:|---:|---:|")
    for split, fields in seed_summary.items():
        for field, st in fields.items():
            a(f"| {split} | {field} | {fmt(st['acc_mean'])} | {fmt(st['acc_std'])} | {fmt(st['f1_mean'])} | {fmt(st['f1_std'])} |")
    a("")
    a("### Shipped Q8_0 next_step per label")
    a("")
    for split, detail in q8_detail.items():
        a(f"#### {split}")
        a("")
        a("| label | support | P | R | F1 |")
        a("|---|---:|---:|---:|---:|")
        for row in detail["next_step"]:
            if row["support"] == 0 and row["predicted"] == 0:
                continue
            a(f"| {row['label']} | {row['support']} | {fmt(row['precision'], 3)} | {fmt(row['recall'], 3)} | {fmt(row['f1'], 3)} |")
        a("")
        a("next_step on gold next_step_clear=true only:")
        a("")
        a("| label | support | P | R | F1 |")
        a("|---|---:|---:|---:|---:|")
        for row in detail["next_step_clear_only"]:
            if row["support"] == 0 and row["predicted"] == 0:
                continue
            a(f"| {row['label']} | {row['support']} | {fmt(row['precision'], 3)} | {fmt(row['recall'], 3)} | {fmt(row['f1'], 3)} |")
        a("")
        held = detail["resubmit_claim_to_insurance"]
        if held:
            a(f"`resubmit_claim_to_insurance` on {split}: support {held['support']}, P {fmt(held['precision'], 3)}, R {fmt(held['recall'], 3)}, F1 {fmt(held['f1'], 3)}. Gold counts and the winner-bf16 22/22 list are in `reports/pub/test_novel_check.md` (train support 2).")
        else:
            a(f"`resubmit_claim_to_insurance` on {split}: no gold rows in the Q8 pred join.")
        a("")
    a("Gold clear counts recorded in `reports/pub/next_step_clear_counts.md`: train 1253/1302, val 186/192, test_iid 180/184, test_novel 205/205.")
    a("")
    a("### C2-full and invalid JSON")
    a("")
    a("`summary_c2_full` and `invalid_json` from each score JSON when present. `reports/pub/c2_full.md` was written before Q8 test_novel preds existed. The novel Q8 rate is from the later score file.")
    a("")
    a("| Model | Split | invented_count | invented_share | invalid_json | Source |")
    a("|---|---|---:|---:|---:|---|")
    for e in results_models:
        if e.get("missing"):
            a(f"| {e['name']} | {e['split']} | UNKNOWN | UNKNOWN | UNKNOWN | `{e['source']}` missing |")
            continue
        c2 = e.get("c2_full") or {}
        share = fmt(c2.get("invented_share")) if c2 else "UNKNOWN"
        a(f"| {e['name']} | {e['split']} | {c2.get('invented_count', 'UNKNOWN')} | {share} | {e.get('invalid_json') if e.get('invalid_json') is not None else 'UNKNOWN'} | `{e['source']}` |")
    a("")
    a("A separate disposition-consistency metric, beyond disposition_code accuracy, is UNKNOWN.")
    a("")
    a("Q8 vs its bf16 parent (seed 4242): `reports/pub/q8_vs_bf16_parent_agreement.md` (test_iid next_step 183/184).")
    a("")
    a("### Allowed claims")
    a("")
    a("Copied from the rerun `reports/pub/significance_q8_vs_gemini.md`. Verdict rule in that file: beats means delta > 0, CI excludes 0, and Holm p < 0.05.")
    a("")
    a(allowed_claims)
    a("")
    a("### Sentiment confusion (Q8_0)")
    a("")
    for split, detail in q8_detail.items():
        a(f"#### {split}")
        a("")
        a("| gold | pred | n |")
        a("|---|---|---:|")
        for row in detail["sentiment_confusion"]:
            a(f"| {row['gold']} | {row['pred']} | {row['n']} |")
        a("")
    a("### next_step disagreements (Q8_0)")
    a("")
    for split, detail in q8_detail.items():
        a(f"#### {split}")
        a("")
        a("| gold | pred | n |")
        a("|---|---|---:|")
        for row in detail["next_step_off_diagonal"]:
            a(f"| {row['gold']} | {row['pred']} | {row['n']} |")
        a("")
    a("### Learning signal")
    a("")
    a("`reports/training_summary.md` val-64 (n=64): first-test 150 steps next_step macro-F1 0.877; winner 3-epoch seed 4242 next_step macro-F1 0.960. Held-out numbers are the score tables above.")
    a("")
    a("### Gemini IDs")
    a("")
    few = load_json(PUB / "fewshot_ids.json")["fewshot_ids"]
    a("Few-shot IDs from `reports/pub/fewshot_ids.json`: " + ", ".join(f"{k}={v}" for k, v in few.items()) + ". Rule in that file: first train example per intent.")
    a("API dates: `reports/pub/gemini_pro_tier_status.md` is dated 2026-11-29. Per-call timestamps live in the cache JSON when that file stores them.")
    a("")
    a("## 4. Qualitative examples")
    a("")
    a(f"Comparison model is `{gem_name}/{gem_setting}` because that setting has a full pred file on both splits. These are the first next_step disagreements in file order, not a hand-picked set. Full excerpts are also in `examples.json`.")
    a("")
    for title, key in (
        ("Ours right, Gemini wrong", "ours_right_gemini_wrong"),
        ("Gemini right, ours wrong", "gemini_right_ours_wrong"),
        ("Both wrong", "both_wrong"),
    ):
        a(f"### {title}")
        a("")
        for ex in picked[key]:
            a(f"#### {ex['id']} ({ex['split']})")
            a("")
            a(f"Gold `{ex['gold']}` · Q8_0 `{ex['ours_q8']}` · {ex['gemini_model']} `{ex['gemini']}`.")
            a("")
            a(ex["reason"])
            a("")
            for turn in ex["excerpt"]:
                a(f"- {turn}")
            a("")
    a("## 5. Project facts")
    a("")
    a("| Marker | Date in file | Source |")
    a("|---|---|---|")
    a("| Training summary | 2026-11-27 | `reports/training_summary.md` |")
    a("| Runs writeup | 2026-11-28 | `reports/GECX_ALL_RUNS_AND_OUTCOMES.md` |")
    a("| GGUF export stamp | 2026-11-28T16:07:42Z | `reports/runC_exports.json` |")
    a("| Prices checked | 2026-11-28 | `reports/pub/cost_latency.md` |")
    a("| Phases 2–4 marked done | 2026-11-28 | `reports/pub/phase2_4_done.md` |")
    a("| Pro status | 2026-11-29 | `reports/pub/gemini_pro_tier_status.md` |")
    a("| Project start | UNKNOWN | no single start stamp in the repo |")
    a("")
    a("Total spend (Fireworks, Gemini API, cloud GPU) and total local GPU hours: UNKNOWN. No ledger with those totals is in the repo. `reports/pub/cost_latency.md` records a rate (Q8 owned about $0.061 per 1,000 calls), not a receipt.")
    a("")
    a("Tools named in the repo: Unsloth (`train/requirements-cuda.lock.txt`), llama.cpp (export notes; commit UNKNOWN), Gemini API (`scripts/phase1_gemini_eval.py`).")
    a("")
    a("Things the files record, one line each:")
    a("")
    a("- `clarify_with_patient` overuse on v1 vs v4 is in `reports/pub/ablation_v1_v4.md` (copied here).")
    a("- Amount-only C2 false positives vs C2-full: `reports/pub/c2_full.md`. Q8 test_novel C2-full invented_count is 14 of 205 in `reports/runC_q8_0_test_novel_score.json`.")
    a("- CallCenterEN labelling was not trained on. Phase 5 is not in this repo (`reports/pub/phase2_4_done.md`). A temporary public sample repo is listed in section 6.")
    a("- Gemini Pro test_novel stopped on the Tier-1 250/day quota (`reports/pub/gemini_pro_tier_status.md`, `reports/pub/gemini_pro_novel_watchdog_status.md`).")
    a("")
    a("## 6. Release readiness")
    a("")
    a("Proposed public layout, not created here: `train/`, `eval/`, `scripts/`, `prompts/`, synthetic `data/sft/`, and `reports/pub/`. Do not publish `.env`, API keys, or CallCenterEN transcripts. Base-model licence obligations: UNKNOWN until the model card is copied into the repo. Generator-model terms for the synthetic data: UNKNOWN beyond the model ids counted above.")
    a("")
    a("Reproduction commands that exist in the repo:")
    a("")
    a("1. Stable source: `reports/gecx_stable_v4_2.jsonl`. SFT counts: `data/sft/export_report.json`.")
    a("2. Train: `train/run_b_pipeline.sh` (WSL, CUDA).")
    a("3. Export: `train/run_c_export_gguf.py`.")
    a("4. Eval: `train/eval_gguf_test_iid.py` and `eval/score.py`. Gemini: `scripts/phase1_gemini_eval.py`.")
    a("")
    a(f"### Name scan ({len(hits)} file hits, {len(git_hits)} git-subject hits)")
    a("")
    a("Needles: Miratech, Hartford, Hartford HealthCare, whole-token HHC, whole-token client, lines containing @, and credential-shaped markers. Values after credential markers are redacted. Full list: `name_scan.json`. The scan did not change any file.")
    a("")
    shown = 0
    for hit in hits:
        if shown >= 250:
            a("")
            a(f"Further hits are in `name_scan.json` (total {len(hits)}).")
            break
        a(f"- `{hit['file']}:{hit['line']}` [{hit['needle']}] {hit['text']}")
        shown += 1
    a("")
    a("Git commit subjects (`git log --all`):")
    a("")
    if not git_hits:
        a("None of those needles appeared in commit subjects.")
    else:
        for hit in git_hits:
            a(f"- [{hit['needle']}] {hit['commit_line']}")
    a("")
    a("### Temporary public repos to delete")
    a("")
    if temp_repos:
        for repo in temp_repos:
            a(f"- {repo.get('url')} ({repo.get('visibility')})")
    else:
        a("The GitHub list returned none, or `gh` was not available. Known from this project: https://github.com/NikhilKodilkar/gecx-ccen-phase5-temp")
    a("")
    a("Nothing in this pack was pushed.")
    a("")
    (OUT / "PUBLICATION_PACK.md").write_text("\n".join(md), encoding="utf-8")

    for name in (
        "PAPER_TABLES.md",
        "significance_q8_vs_gemini.md",
        "cost_latency.md",
        "ablation_v1_v4.md",
        "seeds_ci.md",
        "c2_full.md",
        "test_novel_check.md",
    ):
        src = PUB / name
        if src.exists():
            shutil.copyfile(src, OUT / name)
    print("wrote", OUT)
    print("hits", len(hits), "git", len(git_hits), "repos", len(temp_repos))
    print("pro cache", cache)


if __name__ == "__main__":
    main()
