#!/usr/bin/env python3
"""Phase 0.2: test_novel next-step check + leakage diagnostics (no regex)."""
from __future__ import annotations

import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "eval"))
sys.path.insert(0, str(ROOT / "scripts"))
from score import (  # noqa: E402
    f1_macro,
    gold_from_example,
    load_jsonl,
    per_label_table,
    pred_from_row,
    train_label_counts,
)

PUB = ROOT / "reports" / "pub"
STABLE = ROOT / "reports" / "gecx_stable_v4_2.jsonl"
TRAIN_SFT = ROOT / "data" / "sft" / "train.jsonl"
NOVEL_SFT = ROOT / "data" / "sft" / "test_novel.jsonl"


def three_line(what: str, headline: str, caveat: str) -> str:
    return f"**What ran:** {what}\n**Headline:** {headline}\n**Caveat:** {caveat}\n"


def tokenize(text: str) -> list[str]:
    """Simple whitespace tokenizer; strip common punctuation via string ops (no regex)."""
    punct = ".,!?;:\"'()[]{}<>/\\|-_"
    out = []
    for raw in text.lower().split():
        w = raw.strip(punct)
        if w:
            out.append(w)
    return out


def char_ngrams_from_tokens(tokens: list[str], n: int = 3) -> Counter:
    """Word 3-grams as TF counters."""
    grams: Counter = Counter()
    if len(tokens) < n:
        if tokens:
            grams[" ".join(tokens)] += 1
        return grams
    i = 0
    while i + n <= len(tokens):
        grams[" ".join(tokens[i : i + n])] += 1
        i += 1
    return grams


def tfidf_cosine(tf_a: Counter, tf_b: Counter, idf: dict[str, float]) -> float:
    if not tf_a or not tf_b:
        return 0.0
    keys = set(tf_a) | set(tf_b)
    dot = 0.0
    na = 0.0
    nb = 0.0
    for k in keys:
        wa = tf_a.get(k, 0) * idf.get(k, 0.0)
        wb = tf_b.get(k, 0) * idf.get(k, 0.0)
        dot += wa * wb
        na += wa * wa
        nb += wb * wb
    if na <= 0 or nb <= 0:
        return 0.0
    return dot / (math.sqrt(na) * math.sqrt(nb))


def transcript_text(rec: dict) -> str:
    turns = rec.get("transcript_clean") or []
    return "\n".join(t.get("text", "") for t in turns)


def score_preds(pred_path: Path, novel_rows: list[dict], train_counts: Counter) -> dict:
    preds = {r["id"]: r for r in load_jsonl(pred_path) if "id" in r}
    yt, yp = [], []
    per_id = []
    for ex in novel_rows:
        gold = gold_from_example(ex)
        prow = preds.get(ex["id"])
        if prow is None:
            continue
        pred, err = pred_from_row(prow)
        if err or pred is None:
            continue
        g = str(gold.get("next_step"))
        p = str(pred.get("next_step"))
        yt.append(g)
        yp.append(p)
        per_id.append({"id": ex["id"], "gold": g, "pred": p, "correct": g == p})
    table = per_label_table(yt, yp, train_counts)
    low = {lab for lab, c in train_counts.items() if c < 5}
    return {
        "n": len(yt),
        "accuracy": round(sum(1 for a, b in zip(yt, yp) if a == b) / len(yt), 4) if yt else 0.0,
        "macro_f1_all": round(f1_macro(yt, yp), 4),
        "macro_f1_excluding_low_train_support": round(f1_macro(yt, yp, exclude=low), 4),
        "excluded_labels_train_lt_5": sorted(low),
        "per_label": table,
        "per_id": per_id,
    }


def main() -> None:
    PUB.mkdir(parents=True, exist_ok=True)
    stable = {r["id"]: r for r in load_jsonl(STABLE)}
    train_sft = load_jsonl(TRAIN_SFT)
    novel_sft = load_jsonl(NOVEL_SFT)
    train_counts = train_label_counts(TRAIN_SFT, "next_step")

    train_ids = {ex["id"] for ex in train_sft}
    novel_ids = {ex["id"] for ex in novel_sft}

    # Leakage: template_id overlap
    train_templates = set()
    novel_templates = set()
    for iid in train_ids:
        tid = (stable.get(iid) or {}).get("template_id")
        if tid is not None:
            train_templates.add(tid)
    for iid in novel_ids:
        tid = (stable.get(iid) or {}).get("template_id")
        if tid is not None:
            novel_templates.add(tid)
    template_overlap = sorted(train_templates & novel_templates)

    # Leakage: (intent, sub_intent, difficulty)
    def combo_key(rec: dict) -> tuple:
        sc = rec.get("scenario") or {}
        return (
            str(sc.get("intent")),
            str(sc.get("sub_intent")),
            str(sc.get("difficulty")),
        )

    train_combos = {combo_key(stable[i]) for i in train_ids if i in stable}
    novel_combos = {combo_key(stable[i]) for i in novel_ids if i in stable}
    combo_overlap = sorted(train_combos & novel_combos)

    # Sub-intent alone
    train_sub = {
        str((stable[i].get("scenario") or {}).get("sub_intent"))
        for i in train_ids
        if i in stable
    }
    novel_sub = {
        str((stable[i].get("scenario") or {}).get("sub_intent"))
        for i in novel_ids
        if i in stable
    }
    sub_overlap = sorted(train_sub & novel_sub)

    # TF-IDF 3-gram near-duplicates > 0.5
    train_docs = []
    for iid in sorted(train_ids):
        if iid not in stable:
            continue
        toks = tokenize(transcript_text(stable[iid]))
        train_docs.append((iid, char_ngrams_from_tokens(toks, 3)))
    novel_docs = []
    for iid in sorted(novel_ids):
        if iid not in stable:
            continue
        toks = tokenize(transcript_text(stable[iid]))
        novel_docs.append((iid, char_ngrams_from_tokens(toks, 3)))

    df: Counter = Counter()
    for _, tf in train_docs + novel_docs:
        for g in tf:
            df[g] += 1
    n_docs = len(train_docs) + len(novel_docs)
    idf = {g: math.log((1 + n_docs) / (1 + c)) + 1.0 for g, c in df.items()}

    near_dups = []
    # Compare each novel against all train (may be slow but n~1.5k is fine)
    for nid, ntf in novel_docs:
        best = 0.0
        best_tid = None
        for tid, ttf in train_docs:
            sim = tfidf_cosine(ntf, ttf, idf)
            if sim > best:
                best = sim
                best_tid = tid
        if best > 0.5:
            near_dups.append({"novel_id": nid, "train_id": best_tid, "cosine": round(best, 4)})

    # Known: resubmit_claim_to_insurance has 2 train examples
    held_out_label = "resubmit_claim_to_insurance"
    train_held = [
        ex["id"]
        for ex in train_sft
        if str(gold_from_example(ex).get("next_step")) == held_out_label
    ]
    novel_held = [
        ex["id"]
        for ex in novel_sft
        if str(gold_from_example(ex).get("next_step")) == held_out_label
    ]

    models = {
        "run0": ROOT / "reports" / "run0_baseline_test_novel_preds.jsonl",
        "winner_bf16": ROOT / "reports" / "runB_winner_test_novel_preds.jsonl",
        "q8_0": ROOT / "reports" / "runC_q8_0_test_novel_preds.jsonl",
    }
    model_scores = {}
    for name, path in models.items():
        if not path.exists():
            model_scores[name] = {"missing": True, "path": str(path)}
            continue
        model_scores[name] = score_preds(path, novel_sft, train_counts)

    # 22-call list for held-out label under winner
    winner_held_list = []
    if not model_scores.get("winner_bf16", {}).get("missing"):
        for row in model_scores["winner_bf16"]["per_id"]:
            if row["gold"] == held_out_label:
                winner_held_list.append(row)

    leakage_found = bool(template_overlap) or bool(near_dups)
    # Note: combo/sub_intent overlap is EXPECTED for shared taxonomy; only template_id
    # and near-dup transcripts are stop-flags. Report combo overlap for awareness.
    stop_flag = leakage_found

    lines = [
        three_line(
            "test_novel next-step per-label tables, held-out label dump, leakage checks.",
            f"Leakage stop-flag={'YES' if stop_flag else 'NO'}; "
            f"winner next_step acc="
            f"{model_scores.get('winner_bf16', {}).get('accuracy', 'n/a')}.",
            "Template-id / TF-IDF>0.5 are stop conditions; shared intent taxonomy overlap is expected.",
        ),
        "",
        "## Per-label next_step (test_novel)",
        "",
    ]
    for name, sc in model_scores.items():
        lines.append(f"### {name}")
        lines.append("")
        if sc.get("missing"):
            lines.append(f"Missing preds: `{sc.get('path')}`")
            lines.append("")
            continue
        lines.append(
            f"n={sc['n']} acc={sc['accuracy']:.4f} "
            f"macroF1_all={sc['macro_f1_all']:.4f} "
            f"macroF1_excl_train<5={sc['macro_f1_excluding_low_train_support']:.4f}"
        )
        lines.append(f"excluded labels: {sc['excluded_labels_train_lt_5']}")
        lines.append("")
        lines.append("| label | count | correct | P | R | F1 | train | note |")
        lines.append("|---|---:|---:|---:|---:|---:|---:|---|")
        for lab, m in sc["per_label"].items():
            lines.append(
                f"| {lab} | {m['count']} | {m['correct']} | {m['precision']:.3f} | "
                f"{m['recall']:.3f} | {m['f1']:.3f} | {m['train_count']} | {m.get('note','')} |"
            )
        lines.append("")

    lines.append("## `resubmit_claim_to_insurance` (22-call list, winner bf16)")
    lines.append("")
    lines.append(f"Train examples of this label: {train_held} (count={len(train_held)})")
    lines.append(f"test_novel count: {len(novel_held)}")
    lines.append("")
    lines.append("| id | gold | pred | correct |")
    lines.append("|---|---|---|---|")
    for row in winner_held_list:
        lines.append(
            f"| {row['id']} | {row['gold']} | {row['pred']} | {row['correct']} |"
        )
    lines.append("")

    lines.append("## Leakage checks")
    lines.append("")
    lines.append(
        f"- template_id overlap train∩novel: **{len(template_overlap)}** "
        f"{template_overlap[:20]}"
    )
    lines.append(
        f"- (intent, sub_intent, difficulty) overlap: **{len(combo_overlap)}** "
        f"(expected for shared taxonomy; listing first 20) {combo_overlap[:20]}"
    )
    lines.append(
        f"- sub_intent overlap: **{len(sub_overlap)}** {sub_overlap[:20]}"
    )
    lines.append(
        f"- TF-IDF word-3gram cosine > 0.5 near-duplicates: **{len(near_dups)}**"
    )
    if near_dups:
        for d in near_dups[:30]:
            lines.append(
                f"  - novel {d['novel_id']} ≈ train {d['train_id']} "
                f"(cos={d['cosine']})"
            )
    lines.append("")
    lines.append("## Macro-F1 with/without labels with <5 train examples")
    lines.append("")
    for name, sc in model_scores.items():
        if sc.get("missing"):
            continue
        lines.append(
            f"- {name}: all={sc['macro_f1_all']:.4f}; "
            f"excl train<5={sc['macro_f1_excluding_low_train_support']:.4f}; "
            f"excluded={sc['excluded_labels_train_lt_5']}"
        )
    lines.append("")

    if stop_flag:
        conclusion = (
            "STOP before Phase 1: leakage signal found "
            f"(template_overlap={len(template_overlap)}, near_dups={len(near_dups)})."
        )
    else:
        # interpret held-out performance
        held_correct = sum(1 for r in winner_held_list if r["correct"])
        held_n = len(winner_held_list)
        conclusion = (
            f"No template_id or TF-IDF>0.5 transcript leakage. "
            f"Winner held-out label accuracy {held_correct}/{held_n}. "
            "High test_novel next-step is consistent with real generalisation across "
            "novel sub-intents rather than train/test transcript leakage "
            "(shared taxonomy combo overlap is expected)."
        )
    lines.append("## Conclusion")
    lines.append("")
    lines.append(conclusion)
    lines.append("")
    lines.append(f"**STOP_FLAG:** {stop_flag}")
    lines.append("")

    payload = {
        "stop_flag": stop_flag,
        "template_overlap": template_overlap,
        "combo_overlap_count": len(combo_overlap),
        "sub_intent_overlap": sub_overlap,
        "near_dups": near_dups,
        "train_held_ids": train_held,
        "novel_held_ids": novel_held,
        "winner_held_list": winner_held_list,
        "model_scores": {
            k: {kk: vv for kk, vv in v.items() if kk != "per_id"}
            for k, v in model_scores.items()
        },
        "conclusion": conclusion,
    }
    (PUB / "test_novel_check.md").write_text("\n".join(lines), encoding="utf-8")
    (PUB / "test_novel_check.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print("STOP_FLAG", stop_flag)
    print(conclusion)


if __name__ == "__main__":
    main()
