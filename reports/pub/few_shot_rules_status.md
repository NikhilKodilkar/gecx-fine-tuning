# Flash few_shot+rules — status

**Verdict:** **N/A — skip / do not require for publication pack**

**Time:** 2026-11-29 ~12:53 local

## Why N/A
Phase 1 (`scripts/phase1_gemini_eval.py`) already loads `data/sft/system_prompt.txt`, which includes both rules that `few_shot+rules` would re-append via `RULES_BLOCK`:

- **D8:** Prior authorization for a medication → intent insurance (sub_intent preauth_status)
- **Sentiment:** from the caller's last turns only

So a dedicated `few_shot+rules` Gemini Flash rerun is redundant for the final-checks pack.

## Shell failures (not argparse / not Flash quota)

| Shell | Title | Cause |
|-------|--------|--------|
| **514702** | Run Flash few_shot+rules on test_novel | **Aborted** mid-eval (~90/205, all `err=None`). `status=aborted`, `exit_code=1`. Not quota, not argparse. |
| **975980** | Resume Flash few_shot+rules from cache | **Log file lock** — `Tee-Object` could not open `reports/pub/gemini_flash_few_shot_rules_eval.log` because shell **801929** already held it. `exit_code=4294967295`. |

## Concurrent note
Shell **801929** may still be resuming the same setting from cache. Pack work must **not** wait on it; treat setting as N/A.

## Action
- Do **not** relaunch Flash few_shot+rules
- Final-checks agent **a5ae4f37** continues publication pack without this rerun
