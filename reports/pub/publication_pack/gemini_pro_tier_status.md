# Gemini Pro-tier eval status

**Date:** 2026-12-01 (updated — d8fix novel run COMPLETE)

## Model selection

| Candidate | Probe result | Decision |
|---|---|---|
| `gemini-2.5-pro` | 404 deprecated for new users | rejected |
| `gemini-3.1-pro-preview` | Works with `thinkingBudget=128` (budget 0 rejected: “only works in thinking mode”) | **selected** |
| `gemini-pro-latest` | Aliases to same backend (`gemini-3.1-pro`); **shares** the 250/day Tier-1 quota | not a separate quota escape hatch |

## What completed

| Split | Model / prompt | Status | Artifacts |
|---|---|---|---|
| test_iid (184) | `gemini-3.1-pro-preview` zero_shot, thinkingBudget=128, **original** `system_prompt.txt` | **complete** | `reports/pub/preds/gemini_gemini-3.1-pro-preview_zero_shot_test_iid_preds.jsonl`, score JSON, cache under `reports/pub/cache/gemini-3.1-pro-preview/zero_shot/test_iid/` |
| test_novel (205) | same, original D8 | **incomplete** (old-prompt cache) | Cache: `reports/pub/cache/gemini-3.1-pro-preview/zero_shot/test_novel/` (~70 OK + retryable 429s). **No full preds JSONL**. Appendix only; not primary (rows marked missing). |
| test_novel (205) | zero_shot **`_d8fix`**, `system_prompt_d8fix.txt`, thinkingBudget=128 | **COMPLETE — 205/205 OK (2026-12-01)** | Preds `reports/pub/preds/gemini_gemini-3.1-pro-preview_zero_shot_d8fix_test_novel_preds.jsonl`; score `reports/pub/scores/gemini_gemini-3.1-pro-preview_zero_shot_d8fix_test_novel_score.json`; cache `reports/pub/cache/gemini-3.1-pro-preview/zero_shot_d8fix/test_novel/`; log `reports/pub/gemini_pro_d8fix_resume_attempt3.log`. Significance refreshed. |

## 2026-12-01 resume (attempt 3)

- Probe: single call on `HC-0033` (previously cached 429), no retries → **OK** (8.5 s). Quota had reset.
- Detached run (`Start-Process`, `--workers 2`, `--thinking-budget 128`, `--system-prompt data/sft/system_prompt_d8fix.txt --score`): 23 → 205 OK in ~11 min, **0 × 429**.
- Final cache: **205 OK / 0 error**. Invalid JSON 0/205. Pro d8fix novel acc/F1: intent 0.9805/0.9812, outcome 0.9561/0.9564, next_step 0.9415/0.8048, sentiment 0.7415/0.7438.
- `scripts/significance_q8_vs_gemini.py` rerun once; Pro `zero_shot_d8fix` test_novel rows filled (Q8_0: matches on intent/outcome/next_step/disposition; sentiment inconclusive).
- Probe helper: `scripts/_probe_pro_d8fix.py` (single call, no retry).

## Historical blocker (resolved)

> Quota exceeded for metric: generativelanguage.googleapis.com/generate_requests_per_model_per_day, limit: 250, model: gemini-3.1-pro, description: Generate content requests per day limit exceeded on Tier 1.

2026-11-29 attempts stopped at 23 OK (`HC-0045`); logs `reports/pub/gemini_pro_d8fix_resume_attempt2.log`.

## Config notes

- Setting: **zero_shot only** (as requested)
- Pro requires thinking mode (`thinkingBudget=128`); Phase 1 flash used budget 0 / frontier thinkingLevel
- Original prompt: `data/sft/system_prompt.txt` (Q8 training; **not mutated**)
- Corrected D8 prompt: `data/sft/system_prompt_d8fix.txt`
- d8fix cache layout: `reports/pub/cache/<model>/zero_shot_d8fix/<split>/<id>.json`

## Significance / paper

- Include Pro **test_iid** zero_shot (original D8) vs Q8_0.
- Primary test_novel Gemini rows: Flash `*_d8fix` (6×205) **plus Pro zero_shot_d8fix (205)**.
- Old-prompt novel Pro rows in the significance appendix remain **missing** (original-D8 Pro novel was never completed; not needed for the primary).
