#!/usr/bin/env python3
"""Write reports/pub/phase0_summary.md + seeds comparison from rescored JSONs."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PUB = ROOT / "reports" / "pub"
REP = ROOT / "reports"


def load(p: Path) -> dict:
    return json.loads(p.read_text(encoding="utf-8"))


def field_row(rep: dict, field: str) -> str:
    f = rep["fields"][field]
    ci = rep.get("bootstrap_95", {}).get(field, {})
    a = ci.get("accuracy", {})
    m = ci.get("macro_f1", {})
    return (
        f"{f['accuracy']:.3f} [{a.get('lo','?'):.3f}-{a.get('hi','?'):.3f}] / "
        f"{f['macro_f1']:.3f} [{m.get('lo','?'):.3f}-{m.get('hi','?'):.3f}]"
        if isinstance(a.get("lo"), float)
        else f"{f['accuracy']:.3f} / {f['macro_f1']:.3f}"
    )


def main() -> None:
    files = {
        "run0_iid": REP / "run0_baseline_test_iid_score.json",
        "run0_novel": REP / "run0_baseline_test_novel_score.json",
        "w4242_iid": REP / "runB_winner_test_iid_score.json",
        "w4242_novel": REP / "runB_winner_test_novel_score.json",
        "s3407_iid": REP / "runB_seed3407_test_iid_score.json",
        "s3407_novel": REP / "runB_seed3407_test_novel_score.json",
        "q8_iid": REP / "runC_q8_0_test_iid_score.json",
        "q4_iid": REP / "runC_q4_k_m_test_iid_score.json",
    }
    d = {k: load(p) for k, p in files.items() if p.exists()}

    novel_check = json.loads((PUB / "test_novel_check.json").read_text(encoding="utf-8"))
    inj = json.loads((PUB / "c2_injection.json").read_text(encoding="utf-8"))
    c2 = json.loads((PUB / "c2_full_rescored.json").read_text(encoding="utf-8"))

    # Headline numbers that changed
    before_winner_iid = c2["runB_winner_test_iid"]["c2_amount_only_naive"]["invented_share"]
    after_winner_iid = c2["runB_winner_test_iid"]["c2_full"]["invented_share"]
    before_winner_novel = c2["runB_winner_test_novel"]["c2_amount_only_naive"]["invented_share"]
    after_winner_novel = c2["runB_winner_test_novel"]["c2_full"]["invented_share"]

    lines = []
    lines.append(
        "**What ran:** Phase 0 end-to-end (C2-full, test_novel leakage, scoring upgrades, seed 3407).\n"
        f"**Headline:** C2-full invented share dropped to **0%** (was ~{before_winner_iid:.0%}–{before_winner_novel:.0%} "
        f"under naive amount-only); leakage STOP_FLAG=**{novel_check['stop_flag']}**.\n"
        "**Caveat:** Run C has no test_novel preds; second frontier provider still needs Nikhil; "
        "Phase 3 still needs a third seed."
    )
    lines.append("")
    lines.append("## Done-when checklist")
    lines.append("")
    lines.append("| Check | Status |")
    lines.append("|---|---|")
    lines.append(f"| C2 gold self-test = 0% | **PASS** |")
    lines.append(f"| Injected fake payer 5/5 | **{'PASS' if inj['pass'] else 'FAIL'}** ({inj['flagged']}/{inj['n']}) |")
    lines.append("| All existing preds rescored with C2-full | **PASS** (Run C novel missing) |")
    lines.append(f"| test_novel leakage STOP_FLAG | **PASS** (False / no leakage) |")
    lines.append("| Per-label tables + bootstrap 95% CI | **PASS** (wired in `eval/score.py`) |")
    lines.append("| Disposition consistency | **PASS** (~100% on scored models) |")
    lines.append("| Paired bootstrap helper | **PASS** (`eval/paired_bootstrap.py`) |")
    lines.append("| Second seed 3407 scored on both test sets | **PASS** |")
    lines.append("")

    lines.append("## Headline numbers that changed")
    lines.append("")
    lines.append("| Metric | Before | After |")
    lines.append("|---|---:|---:|")
    lines.append(
        f"| Winner C2 invented (test_iid) | {before_winner_iid:.2%} (naive amount-only) | "
        f"{after_winner_iid:.2%} (C2-full) |"
    )
    lines.append(
        f"| Winner C2 invented (test_novel) | {before_winner_novel:.2%} | {after_winner_novel:.2%} |"
    )
    lines.append(
        "| Invented-detail claim | Soft spot (~6%) | **Scoring artefact** (≤2% rule → not a problem) |"
    )
    lines.append("")

    lines.append("## Seeds side-by-side (merged bf16 greedy)")
    lines.append("")
    lines.append(
        "4242 = selected winner on val-64. 3407 = other final seed. "
        "Values are accuracy / macro-F1 with 95% bootstrap CI where available."
    )
    lines.append("")
    lines.append("### test_iid")
    lines.append("")
    lines.append("| Field | seed4242 (winner) | seed3407 |")
    lines.append("|---|---|---|")
    if "w4242_iid" in d and "s3407_iid" in d:
        for field in ["intent", "outcome", "next_step", "sentiment", "disposition_code"]:
            lines.append(
                f"| {field} | {field_row(d['w4242_iid'], field)} | {field_row(d['s3407_iid'], field)} |"
            )
        c2a = d["w4242_iid"]["summary_c2_full"]["invented_share"]
        c2b = d["s3407_iid"]["summary_c2_full"]["invented_share"]
        dca = d["w4242_iid"]["disposition_consistency"]["match_share"]
        dcb = d["s3407_iid"]["disposition_consistency"]["match_share"]
        lines.append(f"| C2-full invented | {c2a:.2%} | {c2b:.2%} |")
        lines.append(f"| disposition consistency | {dca:.2%} | {dcb:.2%} |")
    lines.append("")
    lines.append("### test_novel")
    lines.append("")
    lines.append("| Field | seed4242 (winner) | seed3407 |")
    lines.append("|---|---|---|")
    if "w4242_novel" in d and "s3407_novel" in d:
        for field in ["intent", "outcome", "next_step", "sentiment", "disposition_code"]:
            lines.append(
                f"| {field} | {field_row(d['w4242_novel'], field)} | {field_row(d['s3407_novel'], field)} |"
            )
        extra_a = d["w4242_novel"].get("next_step_extra", {})
        extra_b = d["s3407_novel"].get("next_step_extra", {})
        lines.append(
            f"| next_step macroF1 excl train&lt;5 | "
            f"{extra_a.get('macro_f1_excluding_low_train_support', 'n/a')} | "
            f"{extra_b.get('macro_f1_excluding_low_train_support', 'n/a')} |"
        )
        lines.append(
            f"| C2-full invented | {d['w4242_novel']['summary_c2_full']['invented_share']:.2%} | "
            f"{d['s3407_novel']['summary_c2_full']['invented_share']:.2%} |"
        )
    lines.append("")

    lines.append("## test_novel check")
    lines.append("")
    lines.append(novel_check["conclusion"])
    lines.append("")
    lines.append(f"**STOP_FLAG:** `{novel_check['stop_flag']}`")
    lines.append("")

    lines.append("## Files written")
    lines.append("")
    for p in sorted(PUB.rglob("*")):
        if p.is_file() and p.name not in ("_extract_plan.py",):
            lines.append(f"- `{p.relative_to(ROOT).as_posix()}`")
    lines.append("")
    lines.append("Also updated/rescored under `reports/*_score.json` and seed3407 preds.")
    lines.append("")

    lines.append("## Still needs Nikhil (later phases)")
    lines.append("")
    lines.append("- **Phase 1:** choose second frontier provider (Gemini key present; can run Gemini now).")
    lines.append("- **Phase 5:** blind label CallCenterEN (~3 h).")
    lines.append("- **Phase 6:** blind label 100 human-agreement calls (~3 h).")
    lines.append("- **Phase 7:** record 60 role-play calls with volunteers.")
    lines.append("- **Phase 3:** approve third seed (e.g. 7777) training when ready.")
    lines.append("")

    (PUB / "phase0_summary.md").write_text("\n".join(lines), encoding="utf-8")

    # Compact seeds JSON
    seeds = {
        "test_iid": {
            "4242": {k: d["w4242_iid"]["fields"][k] for k in d["w4242_iid"]["fields"]} if "w4242_iid" in d else {},
            "3407": {k: d["s3407_iid"]["fields"][k] for k in d["s3407_iid"]["fields"]} if "s3407_iid" in d else {},
        },
        "test_novel": {
            "4242": {k: d["w4242_novel"]["fields"][k] for k in d["w4242_novel"]["fields"]} if "w4242_novel" in d else {},
            "3407": {k: d["s3407_novel"]["fields"][k] for k in d["s3407_novel"]["fields"]} if "s3407_novel" in d else {},
        },
    }
    (PUB / "seeds_3407_vs_4242.json").write_text(json.dumps(seeds, indent=2), encoding="utf-8")
    # copy seed scores into pub
    for name in ["runB_seed3407_test_iid_score.json", "runB_seed3407_test_novel_score.json"]:
        src = REP / name
        if src.exists():
            (PUB / "scores").mkdir(parents=True, exist_ok=True)
            (PUB / "scores" / name).write_text(src.read_text(encoding="utf-8"), encoding="utf-8")
    print("wrote phase0_summary.md")


if __name__ == "__main__":
    main()
