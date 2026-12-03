#!/usr/bin/env python3
"""Write reports/pub/next_step_clear_counts.md"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "eval"))
from score import gold_from_example, load_jsonl  # noqa: E402

OUT = ROOT / "reports" / "pub" / "next_step_clear_counts.md"


def main() -> int:
    lines = [
        "# next_step_clear filter confirmation",
        "",
        "**What:** Gold `next_step_clear=true` counts per split; significance "
        "`next_step_clear_only` filters on gold.",
        "**Headline:** test_novel 205/205 clear; test_iid 180/184.",
        "**Caveat:** Filter applied in `scripts/significance_q8_vs_gemini.py` "
        "`align_field(..., clear_only=True)`.",
        "",
        "## Gold counts",
        "",
        "| Split | n | next_step_clear=true | false |",
        "|---|---:|---:|---:|",
    ]
    for split in ("train", "val", "test_iid", "test_novel"):
        rows = load_jsonl(ROOT / "data" / "sft" / f"{split}.jsonl")
        n = len(rows)
        nc = sum(1 for r in rows if bool(gold_from_example(r).get("next_step_clear")))
        lines.append(f"| {split} | {n} | {nc} | {n - nc} |")
    lines.extend(
        [
            "",
            "## Filter in scoring / significance",
            "",
            "- Field key `next_step_clear_only` maps to score field `next_step` with "
            "`clear_only=True`.",
            "- Rows with gold `next_step_clear` false are skipped before accuracy / F1 / McNemar.",
            "- test_novel: clear-only n equals full next_step n (205) because all gold are clear.",
            "- test_iid: clear-only n = 180 (excludes 4 unclear).",
            "",
            "## Q8 parent (bf16) note",
            "",
            "- Q8_0 GGUF exported from bf16 winner **seed4242** "
            "(`final_lr2e-4_seed4242`), selected on val-64 combo "
            "(outcome+next_step macro-F1). See `reports/runC_exports.json`, "
            "`reports/pub/seeds_ci.md`, `reports/pub/q8_vs_bf16_parent_agreement.json`.",
            "",
        ]
    )
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
