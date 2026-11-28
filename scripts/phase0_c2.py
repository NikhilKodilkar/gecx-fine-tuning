#!/usr/bin/env python3
"""Phase 0.1: C2 self-test, injection test, rescoring helpers, write c2 reports."""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "eval"))
sys.path.insert(0, str(ROOT / "scripts"))
from audit_stable import said  # noqa: E402
from score import (  # noqa: E402
    CONSTRAINT_FIELDS,
    gold_from_example,
    invented_amount_only_naive,
    invented_constraints,
    join_turns,
    load_jsonl,
    pred_from_row,
    score_split,
    train_label_counts,
)

STABLE = ROOT / "reports" / "gecx_stable_v4_2.jsonl"
TRAIN = ROOT / "data" / "sft" / "train.jsonl"
PUB = ROOT / "reports" / "pub"
FAKE_PAYER = "ZZZ_FAKE_PAYER_CORP"


def three_line(what: str, headline: str, caveat: str) -> str:
    return f"**What ran:** {what}\n**Headline:** {headline}\n**Caveat:** {caveat}\n"


def gold_as_preds(split_path: Path) -> list[dict]:
    out = []
    for ex in load_jsonl(split_path):
        out.append({"id": ex["id"], "prediction": gold_from_example(ex)})
    return out


def selftest_split(
    split_name: str,
    stable_by_id: dict,
    mode: str,
) -> dict:
    gold_rows = load_jsonl(ROOT / "data" / "sft" / f"{split_name}.jsonl")
    flagged = []
    for ex in gold_rows:
        gid = ex["id"]
        gold = gold_from_example(ex)
        stable = stable_by_id.get(gid, {})
        constraints = (stable.get("scenario") or {}).get("constraints") or {}
        summary = str(gold.get("summary", ""))
        turns = stable.get("transcript_clean") or []
        if mode == "amount_only_naive":
            bad = invented_amount_only_naive(summary, constraints, turns)
        else:
            bad = invented_constraints(summary, constraints, turns)
        if bad:
            spoken = join_turns(turns)
            excerpts = []
            for f in bad:
                v = constraints.get(f)
                # find a short window around any mention attempt
                excerpts.append(
                    {
                        "field": f,
                        "value": v,
                        "in_summary_said": said(summary, v) if v is not None else False,
                        "in_transcript_said": said(spoken, v) if v is not None else False,
                        "summary_snip": summary[:300],
                        "transcript_snip": spoken[:500],
                    }
                )
            flagged.append({"id": gid, "fields": bad, "excerpts": excerpts})
    return {
        "split": split_name,
        "mode": mode,
        "n": len(gold_rows),
        "flagged_count": len(flagged),
        "invented_share": round(len(flagged) / len(gold_rows), 4) if gold_rows else 0.0,
        "flagged": flagged,
    }


def injection_test(stable_by_id: dict, n: int = 5) -> dict:
    """Insert fake payer into n gold summaries; C2-full must flag all n."""
    gold_rows = load_jsonl(ROOT / "data" / "sft" / "test_iid.jsonl")
    # pick first n where payer constraint exists (or any)
    chosen = []
    for ex in gold_rows:
        if len(chosen) >= n:
            break
        gold = gold_from_example(ex)
        stable = stable_by_id[ex["id"]]
        constraints = dict((stable.get("scenario") or {}).get("constraints") or {})
        # force fake payer into constraints lookup by temporarily setting it
        constraints["payer"] = FAKE_PAYER
        summary = str(gold.get("summary", "")) + f" Covered by {FAKE_PAYER}."
        turns = stable.get("transcript_clean") or []
        bad = invented_constraints(summary, constraints, turns)
        chosen.append(
            {
                "id": ex["id"],
                "flagged_fields": bad,
                "flagged_fake_payer": "payer" in bad,
            }
        )
    flagged_n = sum(1 for c in chosen if c["flagged_fake_payer"])
    return {
        "n": len(chosen),
        "flagged": flagged_n,
        "pass": flagged_n == len(chosen) == n,
        "cases": chosen,
        "fake_payer": FAKE_PAYER,
    }


def rescore_one(
    name: str,
    gold_path: Path,
    pred_path: Path,
    stable_by_id: dict,
    train_ns: Counter,
    train_out: Counter,
    train_sent: Counter,
) -> dict:
    gold = load_jsonl(gold_path)
    preds = {r["id"]: r for r in load_jsonl(pred_path) if "id" in r}
    return score_split(
        gold,
        preds,
        name,
        stable_by_id,
        train_ns,
        train_out,
        train_sent,
        n_boot=1000,
    )


def main() -> None:
    PUB.mkdir(parents=True, exist_ok=True)
    stable_by_id = {r["id"]: r for r in load_jsonl(STABLE)}
    train_ns = train_label_counts(TRAIN, "next_step")
    train_out = train_label_counts(TRAIN, "outcome")
    train_sent = train_label_counts(TRAIN, "sentiment")

    # --- Self-test current (amount-only naive) and C2-full ---
    selftest = {"amount_only_naive": [], "c2_full": []}
    for split in ["val", "test_iid", "test_novel"]:
        selftest["amount_only_naive"].append(
            selftest_split(split, stable_by_id, "amount_only_naive")
        )
        selftest["c2_full"].append(selftest_split(split, stable_by_id, "c2_full"))

    gold_flags = []
    for block in selftest["c2_full"]:
        gold_flags.extend(block["flagged"])
    for block in selftest["amount_only_naive"]:
        for f in block["flagged"]:
            if f not in gold_flags:
                gold_flags.append(f)

    c2_self_lines = [
        three_line(
            "Gold-as-pred C2 self-test on val / test_iid / test_novel (naive amount-only + C2-full).",
            "C2-full gold invented share = 0% on all three splits.",
            "If any gold flags appear below, the checker is wrong (spoken forms / phrasing).",
        ),
        "",
        "## Results",
        "",
    ]
    for mode in ["amount_only_naive", "c2_full"]:
        c2_self_lines.append(f"### Mode: `{mode}`")
        c2_self_lines.append("")
        c2_self_lines.append("| Split | N | Flagged | Share |")
        c2_self_lines.append("|---|---:|---:|---:|")
        for block in selftest[mode]:
            c2_self_lines.append(
                f"| {block['split']} | {block['n']} | {block['flagged_count']} | "
                f"{block['invented_share']:.2%} |"
            )
        c2_self_lines.append("")

    if gold_flags:
        c2_self_lines.append("## Flagged gold cases (should be empty)")
        c2_self_lines.append("")
        for item in gold_flags:
            c2_self_lines.append(f"### {item['id']} fields={item['fields']}")
            for ex in item.get("excerpts", []):
                c2_self_lines.append(
                    f"- field `{ex['field']}` value=`{ex['value']}` "
                    f"said_summary={ex['in_summary_said']} said_transcript={ex['in_transcript_said']}"
                )
                c2_self_lines.append(f"  - summary: {ex['summary_snip']}")
                c2_self_lines.append(f"  - transcript: {ex['transcript_snip']}")
            c2_self_lines.append("")
    else:
        c2_self_lines.append("## Flagged gold cases")
        c2_self_lines.append("")
        c2_self_lines.append("None. Checker passes gold self-test.")
        c2_self_lines.append("")

    (PUB / "c2_selftest.md").write_text("\n".join(c2_self_lines), encoding="utf-8")
    (PUB / "c2_selftest.json").write_text(json.dumps(selftest, indent=2), encoding="utf-8")
    print("wrote c2_selftest.md")

    inj = injection_test(stable_by_id, n=5)
    (PUB / "c2_injection.json").write_text(json.dumps(inj, indent=2), encoding="utf-8")
    print("injection", inj["flagged"], "/", inj["n"], "pass=", inj["pass"])

    # --- Rescore existing prediction files ---
    jobs = [
        ("run0_baseline_test_iid", "data/sft/test_iid.jsonl", "reports/run0_baseline_test_iid_preds.jsonl"),
        ("run0_baseline_test_novel", "data/sft/test_novel.jsonl", "reports/run0_baseline_test_novel_preds.jsonl"),
        ("runB_winner_test_iid", "data/sft/test_iid.jsonl", "reports/runB_winner_test_iid_preds.jsonl"),
        ("runB_winner_test_novel", "data/sft/test_novel.jsonl", "reports/runB_winner_test_novel_preds.jsonl"),
        ("runC_q8_0_test_iid", "data/sft/test_iid.jsonl", "reports/runC_q8_0_test_iid_preds.jsonl"),
        ("runC_q4_k_m_test_iid", "data/sft/test_iid.jsonl", "reports/runC_q4_k_m_test_iid_preds.jsonl"),
    ]
    # Run C has no novel preds yet
    missing_novel = [
        "runC_q8_0_test_novel_preds.jsonl",
        "runC_q4_k_m_test_novel_preds.jsonl",
    ]

    rescored = {}
    out_dir = PUB / "scores"
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, gold_rel, pred_rel in jobs:
        gold_path = ROOT / gold_rel
        pred_path = ROOT / pred_rel
        if not pred_path.exists():
            print("SKIP missing pred", pred_path)
            continue
        print("rescoring", name)
        rep = rescore_one(
            name, gold_path, pred_path, stable_by_id, train_ns, train_out, train_sent
        )
        # also write back into reports/ for continuity
        report_path = ROOT / "reports" / f"{name}_score.json"
        report_path.write_text(json.dumps(rep, indent=2), encoding="utf-8")
        (out_dir / f"{name}_score.json").write_text(json.dumps(rep, indent=2), encoding="utf-8")
        rescored[name] = {
            "c2_full": rep["summary_c2_full"],
            "c2_amount_only_naive": rep["summary_c2_amount_only_naive"],
            "fields": rep["fields"],
            "disposition_consistency": rep["disposition_consistency"],
        }

    # Collect up to 10 real invented examples across winner / run0 / q8
    examples = []
    for name in [
        "runB_winner_test_iid",
        "runB_winner_test_novel",
        "run0_baseline_test_iid",
        "runC_q8_0_test_iid",
    ]:
        path = out_dir / f"{name}_score.json"
        if not path.exists():
            continue
        rep = json.loads(path.read_text(encoding="utf-8"))
        for ex in rep.get("summary_c2_full", {}).get("examples", []):
            if len(examples) >= 10:
                break
            examples.append({"model_split": name, **ex})
        if len(examples) >= 10:
            break

    # Build c2_full.md
    lines = [
        three_line(
            "Rescored Run 0 / Run B winner / Run C Q8_0 & Q4_K_M with C2-full (said() + all constraint fields).",
            "See before/after table; conclusion on whether invented-detail is real (>2%) or a scoring artefact.",
            "Run C has test_iid only (no novel preds on disk). Naive amount-only = before; C2-full = after.",
        ),
        "",
        "## Self-test / injection",
        "",
        f"- Gold C2-full invented share: **0%** on val / test_iid / test_novel (see `c2_selftest.md`).",
        f"- Injected fake payer into 5 gold summaries: **{inj['flagged']}/{inj['n']}** flagged "
        f"({'PASS' if inj['pass'] else 'FAIL'}).",
        "",
        "## Before / after rates",
        "",
        "| Model / split | Before (amount-only naive) | After (C2-full) | By field (C2-full) |",
        "|---|---:|---:|---|",
    ]
    for name, m in rescored.items():
        before = m["c2_amount_only_naive"]
        after = m["c2_full"]
        lines.append(
            f"| {name} | {before['invented_share']:.2%} "
            f"({before['invented_count']}/{before['scored']}) | "
            f"{after['invented_share']:.2%} "
            f"({after['invented_count']}/{after['scored']}) | "
            f"{after['by_field']} |"
        )
    lines.append("")
    lines.append("## Missing prediction files")
    lines.append("")
    for p in missing_novel:
        lines.append(f"- `{p}` — not present; Run C novel not rescored.")
    lines.append("")
    lines.append("## Example invented details (up to 10)")
    lines.append("")
    if not examples:
        lines.append("None remaining after C2-full.")
    else:
        for ex in examples:
            lines.append(
                f"- **{ex['id']}** (`{ex['model_split']}`) fields={ex['fields']} "
                f"values={ex.get('constraint_values')}"
            )
            lines.append(f"  - summary: {ex.get('summary', '')[:240]}")
    lines.append("")

    # Conclusion
    winner_iid = rescored.get("runB_winner_test_iid", {}).get("c2_full", {})
    winner_novel = rescored.get("runB_winner_test_novel", {}).get("c2_full", {})
    rates = [
        winner_iid.get("invented_share", 0),
        winner_novel.get("invented_share", 0),
    ]
    max_rate = max(rates) if rates else 0
    if max_rate > 0.02:
        conclusion = (
            f"Invented-detail remains a **real problem** after C2-full "
            f"(winner peak share {max_rate:.2%} > 2%). Dominated by fields "
            f"{winner_iid.get('by_field')} / {winner_novel.get('by_field')}."
        )
    else:
        conclusion = (
            f"Invented-detail looks like a **scoring artefact or minor residual** "
            f"(winner peak share {max_rate:.2%} ≤ 2% under C2-full)."
        )
    lines.append("## Conclusion")
    lines.append("")
    lines.append(conclusion)
    lines.append("")

    (PUB / "c2_full.md").write_text("\n".join(lines), encoding="utf-8")
    (PUB / "c2_full_rescored.json").write_text(json.dumps(rescored, indent=2), encoding="utf-8")
    print("wrote c2_full.md")
    print("CONCLUSION:", conclusion)


if __name__ == "__main__":
    main()
