#!/usr/bin/env python3
"""Score Gemini Phase-1 preds and write reports/pub/frontier.md."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "eval"))
from score import (  # noqa: E402
    gold_from_example,
    load_jsonl,
    paired_bootstrap_diff,
    pred_from_row,
    score_split,
    train_label_counts,
)

PUB = ROOT / "reports" / "pub"
PREDS = PUB / "preds"
SCORES = PUB / "scores"

MODELS = ("gemini-3.5-flash-lite", "gemini-3.7-flash")
SPLITS = ("test_iid", "test_novel")
SETTING_KEYS = (
    "zero_shot",
    "few_shot",
    "structured",
    "zero_shot_thinking_default",
)

BASELINES = {
    "run0_baseline": {
        "test_iid": PUB / "scores" / "run0_baseline_test_iid_score.json",
        "test_novel": PUB / "scores" / "run0_baseline_test_novel_score.json",
    },
    "bf16_winner_seed4242": {
        "test_iid": PUB / "scores" / "runB_winner_test_iid_score.json",
        "test_novel": PUB / "scores" / "runB_winner_test_novel_score.json",
    },
    "Q8_0": {
        "test_iid": PUB / "scores" / "runC_q8_0_test_iid_score.json",
        "test_novel": None,  # not on disk
    },
}


def load_score(path: Path | None) -> dict | None:
    if path is None or not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def fmt_acc(rep: dict | None, field: str) -> str:
    if not rep:
        return "—"
    f = (rep.get("fields") or {}).get(field) or {}
    acc = f.get("accuracy")
    if acc is None:
        return "—"
    boot = ((rep.get("bootstrap_95") or {}).get(field) or {}).get("accuracy") or {}
    lo, hi = boot.get("lo"), boot.get("hi")
    if lo is not None and hi is not None:
        return f"{acc:.4f} [{lo:.3f},{hi:.3f}]"
    return f"{acc:.4f}"


def fmt_f1(rep: dict | None, field: str) -> str:
    if not rep:
        return "—"
    f = (rep.get("fields") or {}).get(field) or {}
    m = f.get("macro_f1")
    if m is None:
        return "—"
    boot = ((rep.get("bootstrap_95") or {}).get(field) or {}).get("macro_f1") or {}
    lo, hi = boot.get("lo"), boot.get("hi")
    if lo is not None and hi is not None:
        return f"{m:.4f} [{lo:.3f},{hi:.3f}]"
    return f"{m:.4f}"


def c2_share(rep: dict | None) -> str:
    if not rep:
        return "—"
    for key in (
        "summary_c2_full",
        "c2_full",
        "invented_constraints",
        "summary_constraints",
        "summary_check",
        "c2",
    ):
        c2 = rep.get(key) or {}
        if "invented_share" in c2:
            share = c2["invented_share"]
            n = c2.get("invented_count")
            scored = c2.get("scored")
            if n is not None and scored is not None:
                return f"{share:.2%} ({n}/{scored})"
            return f"{share:.2%}"
    return "—"


def invalid_rate(rep: dict | None) -> str:
    if not rep:
        return "—"
    n = rep.get("n_gold") or 0
    inv = rep.get("invalid_json") or 0
    miss = rep.get("missing_predictions") or 0
    if not n:
        return "—"
    return f"{(inv + miss) / n:.2%} ({inv + miss}/{n})"


def score_gemini(model: str, setting_key: str, split: str) -> dict | None:
    pred_path = PREDS / f"gemini_{model}_{setting_key}_{split}_preds.jsonl"
    if not pred_path.exists():
        return None
    gold = load_jsonl(ROOT / "data" / "sft" / f"{split}.jsonl")
    pred_rows = load_jsonl(pred_path)
    pred_by_id = {r["id"]: r for r in pred_rows if "id" in r}
    stable_path = ROOT / "reports" / "gecx_stable_v4_2.jsonl"
    stable_by_id = (
        {r["id"]: r for r in load_jsonl(stable_path)} if stable_path.exists() else {}
    )
    train_path = ROOT / "data" / "sft" / "train.jsonl"
    rep = score_split(
        gold,
        pred_by_id,
        f"gemini_{model}_{setting_key}_{split}",
        stable_by_id,
        train_label_counts(train_path, "next_step"),
        train_label_counts(train_path, "outcome"),
        train_label_counts(train_path, "sentiment"),
        n_boot=1000,
    )
    out = SCORES / f"gemini_{model}_{setting_key}_{split}_score.json"
    SCORES.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rep, indent=2), encoding="utf-8")
    return rep


def labels_aligned(gold_rows: list[dict], pred_a: dict, pred_b: dict, field: str):
    yt, ya, yb = [], [], []
    for g in gold_rows:
        gid = g["id"]
        if gid not in pred_a or gid not in pred_b:
            continue
        gold = gold_from_example(g)
        pa, ea = pred_from_row(pred_a[gid])
        pb, eb = pred_from_row(pred_b[gid])
        if ea or eb or pa is None or pb is None:
            continue
        if field not in gold or field not in pa or field not in pb:
            continue
        yt.append(str(gold[field]))
        ya.append(str(pa[field]))
        yb.append(str(pb[field]))
    return yt, ya, yb


def paired_vs_q8(model: str, setting_key: str, split: str) -> dict | None:
    """Paired bootstrap: Gemini - Q8_0 (positive = Gemini better). Only test_iid has Q8 preds."""
    if split != "test_iid":
        return None
    q8_pred = ROOT / "reports" / "runC_q8_0_test_iid_preds.jsonl"
    # try alternate locations
    alts = [
        q8_pred,
        ROOT / "reports" / "pub" / "preds" / "runC_q8_0_test_iid_preds.jsonl",
        ROOT / "reports" / "runC" / "q8_0_test_iid_preds.jsonl",
    ]
    q8_path = None
    for p in alts:
        if p.exists():
            q8_path = p
            break
    gem_path = PREDS / f"gemini_{model}_{setting_key}_{split}_preds.jsonl"
    if q8_path is None or not gem_path.exists():
        return {"available": False, "reason": "missing_preds"}
    gold = load_jsonl(ROOT / "data" / "sft" / f"{split}.jsonl")
    gem = {r["id"]: r for r in load_jsonl(gem_path)}
    q8 = {r["id"]: r for r in load_jsonl(q8_path)}
    out = {"available": True, "q8_pred_path": str(q8_path.as_posix()), "fields": {}}
    for field in ("next_step", "outcome", "intent"):
        yt, yg, yq = labels_aligned(gold, gem, q8, field)
        if not yt:
            out["fields"][field] = {"n": 0}
            continue
        diff = paired_bootstrap_diff(yt, yg, yq, metric="accuracy", n_boot=1000, seed=0)
        out["fields"][field] = {"n": len(yt), **diff}
    return out


def token_totals_from_summary(model: str, setting_key: str, split: str) -> dict:
    path = PUB / f"gemini_{model}_{setting_key}_{split}_summary.json"
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def decision_claim(diff: dict | None) -> str:
    if not diff or not diff.get("available"):
        return "n/a (no Q8 preds or unpaired)"
    # use next_step as primary claim field
    ns = (diff.get("fields") or {}).get("next_step") or {}
    if not ns or ns.get("n", 0) == 0:
        return "n/a"
    d = ns.get("diff_point", 0.0)
    sig = ns.get("significant", False)
    # Gemini - Q8; positive = Gemini better
    if abs(d) <= 0.03 and not sig:
        return f"matches Q8_0 on next_step (Δ={d:+.4f}, n.s.)"
    if d > 0 and sig:
        return f"beats Q8_0 on next_step (Δ={d:+.4f}, sig)"
    if d < 0 and sig:
        return f"behind Q8_0 on next_step (Δ={d:+.4f}, sig)"
    return f"vs Q8_0 next_step Δ={d:+.4f} (n.s.)"


def main() -> int:
    gemini_reps: dict[tuple[str, str, str], dict] = {}
    paired: dict[tuple[str, str, str], dict | None] = {}
    summaries: dict[tuple[str, str, str], dict] = {}

    for model in MODELS:
        for setting_key in SETTING_KEYS:
            for split in SPLITS:
                print(f"scoring {model} {setting_key} {split} ...")
                rep = score_gemini(model, setting_key, split)
                if rep:
                    gemini_reps[(model, setting_key, split)] = rep
                paired[(model, setting_key, split)] = paired_vs_q8(model, setting_key, split)
                summaries[(model, setting_key, split)] = token_totals_from_summary(
                    model, setting_key, split
                )

    baseline_reps = {
        name: {sp: load_score(paths[sp]) for sp in SPLITS}
        for name, paths in BASELINES.items()
    }

    # Headline: best Gemini next_step on each split among completed
    best_lines = []
    for split in SPLITS:
        best = None
        for (model, sk, sp), rep in gemini_reps.items():
            if sp != split:
                continue
            acc = ((rep.get("fields") or {}).get("next_step") or {}).get("accuracy")
            if acc is None:
                continue
            if best is None or acc > best[0]:
                best = (acc, model, sk)
        if best:
            best_lines.append(
                f"{split}: best Gemini next_step={best[0]:.4f} ({best[1]} / {best[2]})"
            )
        else:
            best_lines.append(f"{split}: no Gemini scores yet")

    winner_iid = ((baseline_reps["bf16_winner_seed4242"]["test_iid"] or {}).get("fields") or {}).get(
        "next_step", {}
    ).get("accuracy")
    q8_iid = ((baseline_reps["Q8_0"]["test_iid"] or {}).get("fields") or {}).get(
        "next_step", {}
    ).get("accuracy")

    lines = []
    lines.append(
        f"**What:** Phase 1 Gemini frontier baselines on test_iid (184) + test_novel (205). "
        f"**Headline:** {best_lines[0]}; {best_lines[1]}. "
        f"bf16 winner next_step iid={winner_iid}; Q8_0 iid={q8_iid}. "
        f"**Caveat:** Second provider skipped (Nikhil has not chosen); Q8_0 novel preds not on disk."
    )
    lines.append("")
    lines.append("# Frontier baselines — Phase 1 (Gemini)")
    lines.append("")
    lines.append("**Status:** Gemini settings scored below. Second provider: **SKIP** (not chosen yet).")
    lines.append("**Evaluation only** — Gemini outputs must never be used for training / few-shot pools / prompt tuning.")
    lines.append("")
    lines.append("## Models")
    lines.append("")
    lines.append("| Role | Model ID |")
    lines.append("|---|---|")
    lines.append("| Fast / cheap | `gemini-3.5-flash-lite` |")
    lines.append("| Flagship | `gemini-3.7-flash` (JSON MIME) |")
    lines.append("")
    lines.append("Settings: `zero_shot` (thinking minimal/LOW), `few_shot` (5 fixed train IDs),")
    lines.append("`structured` (API `responseMimeType`+`responseSchema`),")
    lines.append("`zero_shot_thinking_default` (API default thinking).")
    lines.append("")

    for split in SPLITS:
        lines.append(f"## {split}")
        lines.append("")
        lines.append(
            "| System | next_step acc [95% CI] | next_step macro-F1 | outcome acc | intent acc | invalid | C2-full |"
        )
        lines.append("|---|---|---|---|---|---|---|")

        for bname in ("run0_baseline", "bf16_winner_seed4242", "Q8_0"):
            rep = baseline_reps[bname].get(split)
            label = {
                "run0_baseline": "Run 0 (base)",
                "bf16_winner_seed4242": "bf16 winner seed4242",
                "Q8_0": "Q8_0",
            }[bname]
            lines.append(
                f"| {label} | {fmt_acc(rep, 'next_step')} | {fmt_f1(rep, 'next_step')} | "
                f"{fmt_acc(rep, 'outcome')} | {fmt_acc(rep, 'intent')} | "
                f"{invalid_rate(rep)} | {c2_share(rep)} |"
            )

        for model in MODELS:
            for sk in SETTING_KEYS:
                rep = gemini_reps.get((model, sk, split))
                if not rep:
                    lines.append(
                        f"| `{model}` / {sk} | — | — | — | — | — | — |"
                    )
                    continue
                lines.append(
                    f"| `{model}` / {sk} | {fmt_acc(rep, 'next_step')} | {fmt_f1(rep, 'next_step')} | "
                    f"{fmt_acc(rep, 'outcome')} | {fmt_acc(rep, 'intent')} | "
                    f"{invalid_rate(rep)} | {c2_share(rep)} |"
                )
        lines.append("")

    lines.append("## Paired tests vs Q8_0 (test_iid only)")
    lines.append("")
    lines.append(
        "Paired bootstrap of accuracy difference (Gemini − Q8_0); significant if 95% CI excludes 0. "
        "Claim language follows master-plan §8 (±3 pts + n.s. → matches)."
    )
    lines.append("")
    lines.append("| Gemini setting | next_step Δ [lo,hi] | sig? | claim |")
    lines.append("|---|---|---|---|")
    for model in MODELS:
        for sk in SETTING_KEYS:
            pr = paired.get((model, sk, "test_iid"))
            if not pr or not pr.get("available"):
                lines.append(f"| `{model}` / {sk} | — | — | {decision_claim(pr)} |")
                continue
            ns = (pr.get("fields") or {}).get("next_step") or {}
            lines.append(
                f"| `{model}` / {sk} | {ns.get('diff_point', '—')} "
                f"[{ns.get('lo', '—')},{ns.get('hi', '—')}] | "
                f"{ns.get('significant')} | {decision_claim(pr)} |"
            )
    lines.append("")

    lines.append("## Tokens & latency (from run summaries)")
    lines.append("")
    lines.append("| Model | setting | split | n_ok/n | prompt tok | cand tok | total tok | mean latency ms |")
    lines.append("|---|---|---|---|---:|---:|---:|---:|")
    total_prompt = 0
    total_cand = 0
    total_all = 0
    for model in MODELS:
        for sk in SETTING_KEYS:
            for split in SPLITS:
                s = summaries.get((model, sk, split)) or {}
                if not s:
                    continue
                tt = s.get("token_totals") or {}
                p = tt.get("prompt_tokens") or 0
                c = tt.get("candidates_tokens") or 0
                t = tt.get("total_tokens") or 0
                total_prompt += p
                total_cand += c
                total_all += t
                lines.append(
                    f"| `{model}` | {sk} | {split} | {s.get('n_ok')}/{s.get('n')} | "
                    f"{p} | {c} | {t} | {s.get('latency_ms_mean')} |"
                )
    lines.append("")
    lines.append(
        f"**Logged token totals across completed Gemini summaries:** "
        f"prompt={total_prompt}, candidates={total_cand}, total={total_all}."
    )
    lines.append("Cost $/1k calls deferred to Phase 2 (`cost_latency.md`) with dated pricing links.")
    lines.append("")
    lines.append("## Second provider")
    lines.append("")
    lines.append("**SKIP for now** — Nikhil has not chosen the second frontier provider.")
    lines.append("")
    lines.append("## Pointers")
    lines.append("")
    lines.append("| Artifact | Path |")
    lines.append("|---|---|")
    lines.append("| Cache | `reports/pub/cache/<model>/<split>/<id>__<setting>.json` |")
    lines.append("| Preds | `reports/pub/preds/gemini_*_preds.jsonl` |")
    lines.append("| Scores | `reports/pub/scores/gemini_*_score.json` |")
    lines.append("| Few-shot IDs | `reports/pub/fewshot_ids.json` |")
    lines.append("| Model IDs | `reports/pub/gemini_models.md` |")
    lines.append("")

    out = PUB / "frontier.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {out}")

    # also dump paired json
    paired_path = PUB / "frontier_paired_vs_q8.json"
    serial = {
        f"{m}/{sk}/{sp}": paired.get((m, sk, sp))
        for m in MODELS
        for sk in SETTING_KEYS
        for sp in SPLITS
    }
    paired_path.write_text(json.dumps(serial, indent=2), encoding="utf-8")
    print(f"wrote {paired_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
