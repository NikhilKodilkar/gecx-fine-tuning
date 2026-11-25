# Stable audit v2 — before / after

**Date:** 2026-11-25  
**Input:** `reports/gecx_stable_1782.jsonl`  
**Output:** `reports/gecx_stable_v2.jsonl` (1771 rows; 11 dropped after summary regen)  
**Also:** `reports/gecx_quarantine_v2.jsonl` (289, same rules)  
**Review queue:** `reports/review_queue_v2.md` (260 items)

Defaults applied: D1–D5 (new next-step labels, regenerate summaries, sentiment from last two caller turns, no rename of existing names, apply to quarantine).

## Before / after (stable set)

| Check | Before (1782) | After (1771) | Target |
|---|---|---|---|
| C1_clarify_no_question | 480 | **1** (`HC-2780`) | 0 |
| C2_summary_value_not_in_call | 70 | **0** | 0 |
| C3a_grudging_end_not_negative | 103 | **2** | person-confirmed only |
| C3b_warm_end_labelled_neutral | 101 | **45** | review (many borderline "thanks") |
| C3c_warm_end_labelled_negative | 13 | **11** | person-confirmed only |
| Share of `clarify_with_patient` | 46% | **2.8%** (50 / 1771) | ~15–20% |

## What changed

- **911** stable records have `meta.audit_changes`.
- **11** dropped (summary still invented unspoken constraint values after 2 tries):  
  `HC-0095`, `HC-0605`, `HC-0703`, `HC-0773`, `HC-0829`, `HC-1276`, `HC-1374`, `HC-2550`, `HC-2566`, `HC-2576`, `HC-2967`.
- **12** outcome mismatch flags (next_step changed; outcome left unchanged for human review) — see review queue.
- Top new next steps after relabel: `patient_to_call_back_with_info` (318), `clinic_to_call_back` (242), then existing specific callbacks.

## Remaining for Nikhil sign-off

1. `HC-2780` — still `clarify_with_patient` with no `?` in last two agent turns (C1).
2. C3a leftovers: `HC-0379`, `HC-0680`.
3. C3b/C3c leftovers (45 + 11) — many are borderline politeness; review queue lists test/val/low-confidence changes.
4. 12 outcome flags where next_step and outcome may disagree.
5. Full review queue: 260 rows in `reports/review_queue_v2.md`.

## Pipeline / code updates already landed

- Taxonomy: new next steps + stricter `clarify_with_patient` + `sentiment_definitions` + expanded `valid_combos`.
- Summarizer: transcript-only payload; reject invented constraint values.
- Validator: reject `clarify_with_patient` when last two agent turns have no `?`.
- Generator ending locks updated for the new next steps.
- Audit script: `scripts/audit_stable.py`.

## P2 (next generation run only)

Agent-name concentration unchanged in v2 (Dana still ~58%). Name-pool sampling is still outstanding for the **next** generation run (D4).
