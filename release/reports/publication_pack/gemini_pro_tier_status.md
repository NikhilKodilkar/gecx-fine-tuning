# Gemini Pro-tier eval status

**Date:** 2026-11-29 (updated — d8fix novel resume attempt)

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
| test_novel (205) | same, original D8 | **incomplete** (old-prompt cache) | Cache: `reports/pub/cache/gemini-3.1-pro-preview/zero_shot/test_novel/` (~70 OK + retryable 429s). **No full preds JSONL**. Appendix only; not primary. |
| test_novel (205) | zero_shot **`_d8fix`**, `system_prompt_d8fix.txt`, thinkingBudget=128 | **INCOMPLETE — 429** | **23 OK / 205**; 7 cached HTTP 429; **182 remaining**. Resume 2026-11-29 ~19:03 EDT still 429; second resume 2026-11-29 night progressed to ~30/205 then 429 on `HC-0045`; stopped. **No full preds JSONL.** Significance **not** refreshed for Pro novel. See `publication_pack/final_facts.md` §3. |

## Blocker (exact)

> Quota exceeded for metric: generativelanguage.googleapis.com/generate_requests_per_model_per_day, limit: 250, model: gemini-3.1-pro, description: Generate content requests per day limit exceeded on Tier 1.

**d8fix resume 2026-11-29 ~19:03:** Rewrote prior 429 cache entries; all still 429. Stopped after confirming quota (avoid burning hours on retries). Remaining then: **194/205**.

**d8fix resume attempt 2 (2026-11-29 night / 2026-11-30 UTC):** Live calls succeeded briefly (cache OK **23**); hit same daily Tier-1 250/day quota at ~30/205 (`HC-0045`). Stopped. Remaining: **182/205**. Log: `reports/pub/gemini_pro_d8fix_resume_attempt2.log`.

Resume after daily quota reset with:

```powershell
python -u scripts/phase1_gemini_eval.py --models gemini-3.1-pro-preview --splits test_novel --settings zero_shot --thinking-budget 128 --workers 1 --system-prompt data/sft/system_prompt_d8fix.txt --score
```

Then:

```powershell
python -u scripts/significance_q8_vs_gemini.py
```

(Cache path `zero_shot_d8fix` is retryable for 429 entries; do not reuse old-prompt Pro novel cache for this comparison.)

## Config notes

- Setting: **zero_shot only** (as requested)
- Pro requires thinking mode (`thinkingBudget=128`); Phase 1 flash used budget 0 / frontier thinkingLevel
- Original prompt: `data/sft/system_prompt.txt` (Q8 training; **not mutated**)
- Corrected D8 prompt: `data/sft/system_prompt_d8fix.txt`
- d8fix cache layout: `reports/pub/cache/<model>/zero_shot_d8fix/<split>/<id>.json`

## Significance / paper

- Include Pro **test_iid** zero_shot (original D8) vs Q8_0 when preds exist.
- Primary test_novel Gemini rows: Flash `*_d8fix` (complete 6×205).
- Mark Pro **test_novel** d8fix as missing with the quota reason above — no fabricated rows.
- Old-prompt novel Gemini rows live in the significance **appendix** (“original D8 wording”).
