#!/usr/bin/env python3
"""Write reports/pub/publication_pack/paper_facts.md (+ mirror under reports/pub/)."""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PUB = ROOT / "reports" / "pub"
PACK = PUB / "publication_pack"


def word_count(text: str) -> int:
    return len([w for w in text.replace("\n", " ").split(" ") if w.strip()])


def fmt_counts(d: dict) -> str:
    lines = ["| Label | Count |", "|---|---:|"]
    for k, v in d.items():
        lines.append(f"| `{k}` | {v} |")
    return "\n".join(lines)


def example_md(ex: dict) -> str:
    lines = []
    lines.append(f"### {ex['id']} — {ex['kind'].replace('_', ' ')}")
    lines.append("")
    lines.append(f"Total turns: {ex['total_turns']}. Key turns (setup + closing):")
    lines.append("")
    for t in ex["key_turns"]:
        lines.append(f"- **T{t['i']} ({t['speaker']}):** {t['text']}")
    lines.append("")
    g, q, gem = ex["gold"], ex["q8"], ex["gemini_3_7_flash_few_shot_d8fix"]
    lines.append("| | gold | Q8_0 | Gemini 3.7 Flash few_shot_d8fix |")
    lines.append("|---|---|---|---|")
    for f in ["intent", "outcome", "next_step", "sentiment", "disposition_code"]:
        lines.append(f"| {f} | `{g.get(f)}` | `{q.get(f)}` | `{gem.get(f)}` |")
    lines.append("")
    lines.append(f"**Reason:** {ex['reason']}")
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    labs = json.loads((PUB / "_paper_facts_labels.json").read_text(encoding="utf-8-sig"))
    examples = json.loads((PUB / "_paper_facts_examples.json").read_text(encoding="utf-8"))

    all_words: list[int] = []
    all_minutes: list[float] = []
    for sp in ["train", "val", "test_iid", "test_novel"]:
        for line in (ROOT / "data" / "sft" / f"{sp}.jsonl").read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            ex = json.loads(line)
            user = ""
            for m in ex["messages"]:
                if m.get("role") == "user":
                    user = m.get("content", "")
                    break
            t = user
            if t.startswith("Transcript:"):
                t = t[len("Transcript:") :].lstrip("\n")
            w = word_count(t)
            all_words.append(w)
            all_minutes.append(w / 150.0)

    words_mean = sum(all_words) / len(all_words)
    mins_mean = sum(all_minutes) / len(all_minutes)
    mins_med = sorted(all_minutes)[len(all_minutes) // 2]

    md: list[str] = []
    md.append("# Paper facts (GECX synthetic post-call labeling)")
    md.append("")
    md.append(f"**Date:** {date.today().isoformat()}")
    md.append(
        "**Sources:** `reports/GECX_FINAL_REVIEW_AND_TRAINING.md`, "
        "`reports/GECX_FINAL_v4_WRITEUP.md`, `reports/stable_audit_v*.md`, "
        "`reports/issues_*.json`, `reports/gecx_stable_*.jsonl`, "
        "`reports/gecx_quarantine_*.jsonl`, `data/sft/*`, "
        "`reports/pub/publication_pack/results_all.json`."
    )
    md.append("")
    md.append("## A. Dataset funnel (v1 → v4.2)")
    md.append("")
    md.append(
        "Transcripts were **never regenerated** after the initial generation batch. "
        "v2→v4.2 changed labels, schema, quarantine, and export only."
    )
    md.append("")
    md.append("### Generation / acceptance pool")
    md.append("")
    md.append("| Stage | Count | Notes / source |")
    md.append("|---|---:|---|")
    md.append(
        "| Scenarios generated (raw generator attempts) | **UNKNOWN** | "
        "**Source gap:** audits document accepted + quarantined pools, "
        "not pre-acceptance reject totals. |"
    )
    md.append(
        "| Earliest documented accepted pool (pipeline + blind re-read) | **2,071** | "
        "1,782 consensus-stable + 289 quarantine "
        "(`README_gecx_stable_1782.md`, `gecx_quarantine_v2.jsonl`). |"
    )
    md.append(
        "| Generator models on final stable | 1,941 | "
        "DeepSeek on all stable rows (`results_all.json` `generator_models`). |"
    )
    md.append("")
    md.append("### Version timeline (stable n)")
    md.append("")
    md.append("| Version | Stable n | Quarantine n | What changed |")
    md.append("|---|---:|---:|---|")
    md.append(
        "| v1 (`gecx_stable_1782`) | 1,782 | 289 | "
        "Consensus-stable after kimi blind re-read. |"
    )
    md.append(
        "| v2 | 1,771 | 289 | "
        "C1–C5 audit fixes; **11 dropped** (C2 summary still invented after regen tries). |"
    )
    md.append(
        "| v3 | 2,023 | 289 | "
        "+252 promoted from quarantine; `next_step_clear`; scenario sync. |"
    )
    md.append(
        "| v4 | 1,935 | 381 | "
        "D10 sweep (−98 drift from stable); R1+REVIEW promotes; D8 intent sync. |"
    )
    md.append(
        "| v4.1 | 1,941 | 384 | "
        "D10R: restore 9 balance-holds; drop 3 true disputes. |"
    )
    md.append(
        "| **v4.2** | **1,941** | **384** | "
        "DISP recomputed (68 stable); SFT export 1,883. |"
    )
    md.append("")
    md.append("### Checks C1–C6 and D10 (flag / drop semantics)")
    md.append("")
    md.append(
        "C1–C6 are **audit flags** on labelled transcripts (`scripts/audit_stable.py`). "
        "Most reduce via **relabel**, not quarantine. Hard drops called out explicitly."
    )
    md.append("")
    md.append(
        "| Check | Meaning | Baseline flags (`issues_baseline.json`) | "
        "After v2 | v4.2 residual (`issues_v4_2.json`) | "
        "Dropped / quarantined by this check |"
    )
    md.append("|---|---|---:|---:|---:|---|")
    md.append(
        "| **C1** clarify_no_question | `clarify_with_patient` without clear ask | "
        "480 | **1** (HC-2780) | 1 allowlisted | 0 hard drops (allowlist). |"
    )
    md.append(
        "| **C2** summary_value_not_in_call | Invented constraint in summary | "
        "70 | **0** remaining; **11 IDs dropped** | 0 | **11 dropped** at v2. |"
    )
    md.append(
        "| **C3a** grudging_end_not_negative | Sentiment | 103 | 2 | 11 | "
        "0 (relabel / review). |"
    )
    md.append(
        "| **C3b** warm_end_labelled_neutral | Sentiment | 101 | 45 | 65 | "
        "0 (relabel / review). |"
    )
    md.append(
        "| **C3c** warm_end_labelled_negative | Sentiment | 13 | 11 | 13 | "
        "0 (relabel / review). |"
    )
    md.append(
        "| **C4a** callback_needed_no_callback_promised | Outcome/next sync | "
        "50 | 50 | 59 | 0 (flags; not D10). |"
    )
    md.append(
        "| **C4b** next_none_but_callback_promised | Outcome/next sync | "
        "7 | 7 | 6 | 0. |"
    )
    md.append(
        "| **C5** dob_fact_not_in_call | DOB in summary not said | "
        "5 | 5 | 6 | 0 documented drops. |"
    )
    md.append(
        "| **C6** possible real phone / SSN | PII-looking strings | "
        "**UNKNOWN / 0 in issue dumps** | — | **0 keys** in `issues_*.json` | "
        "**UNKNOWN** as generation filter; no C6 quarantine list in audits. |"
    )
    md.append(
        "| **D10** appt/cancel → billing drift | Quarantine | — | — | "
        "**119** D10-ish in `gecx_quarantine_v4_2` | "
        "**Primary quarantine rule**; v4 removed 98 from stable; v4.1 −3/+9 net. |"
    )
    md.append("")
    md.append(
        "`results_all.json` `audit_changes_by_check_id` on stable v4.2 "
        "(field edits, not drops): C1=845, C2=67, C3=92, C3a=97, C3b=57, C3c=3, "
        "D10S=9, D10R=9, DISP=68, NSC=103, …"
    )
    md.append("")
    md.append("### Final split counts (v4.2 → SFT)")
    md.append("")
    md.append("| Split | Stable | Exported to `data/sft` |")
    md.append("|---|---:|---:|")
    md.append("| train | 1,302 | 1,302 |")
    md.append("| val | 192 | 192 |")
    md.append("| test_iid | 184 | 184 |")
    md.append("| test_novel | 205 | 205 |")
    md.append("| unassigned_held_out | 58 | **0** (excluded) |")
    md.append("| **Total** | **1,941** | **1,883** |")
    md.append("| quarantine (never train) | — | 384 in `gecx_quarantine_v4_2.jsonl` |")
    md.append("")
    md.append("## B. Label lists with counts (SFT gold)")
    md.append("")
    md.append(
        "Source: assistant JSON in `data/sft/{train,val,test_iid,test_novel}.jsonl`."
    )
    md.append("")
    for sp in ["train", "val", "test_iid", "test_novel"]:
        d = labs[sp]
        md.append(f"### `{sp}` (n={d['n']})")
        md.append("")
        for field in ["outcome", "next_step", "sentiment", "disposition_code"]:
            md.append(f"#### {field}")
            md.append("")
            md.append(fmt_counts(d["labels"][field]))
            md.append("")

    md.append("## C. Qualitative examples (test_novel)")
    md.append("")
    md.append(
        "Comparator: **Q8_0** (`reports/runC_q8_0_test_novel_preds.jsonl`) vs "
        "**gemini-3.7-flash / few_shot_d8fix** "
        "(`reports/pub/preds/gemini_gemini-3.7-flash_few_shot_d8fix_test_novel_preds.jsonl`)."
    )
    md.append(
        "“Right” = intent, outcome, next_step (if `next_step_clear`), and sentiment "
        "all match gold."
    )
    md.append("")
    md.append("### Q8_0 right, Gemini wrong (2)")
    md.append("")
    for ex in examples:
        if ex["kind"] == "q8_right_gemini_wrong":
            md.append(example_md(ex))
    md.append("### Gemini right, Q8_0 wrong (2)")
    md.append("")
    for ex in examples:
        if ex["kind"] == "gemini_right_q8_wrong":
            md.append(example_md(ex))

    md.append("## D. Average call length")
    md.append("")
    md.append(
        "**Method:** No call timestamps / duration fields in `gecx_stable_v4_2` or "
        "SFT rows. Estimated as **transcript word count ÷ 150 wpm** on the SFT user "
        "transcript (noisy `transcript`)."
    )
    md.append("")
    md.append("| Split | n | Mean words | Mean minutes @ 150 wpm |")
    md.append("|---|---:|---:|---:|")
    for sp in ["train", "val", "test_iid", "test_novel"]:
        d = labs[sp]
        md.append(
            f"| {sp} | {d['n']} | {d['words_mean']:.1f} | "
            f"{d['minutes_words_150wpm_mean']:.2f} |"
        )
    md.append(f"| **all SFT** | {len(all_words)} | {words_mean:.1f} | {mins_mean:.2f} |")
    md.append("")
    md.append(f"Median minutes (all SFT @ 150 wpm): **{mins_med:.2f}**.")
    md.append("")

    text = "\n".join(md)
    for dest in [PACK / "paper_facts.md", PUB / "paper_facts.md"]:
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(text, encoding="utf-8")
        print("wrote", dest)


if __name__ == "__main__":
    main()
