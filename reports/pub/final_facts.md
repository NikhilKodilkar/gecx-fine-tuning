# Final facts (paper)

**Date:** 2026-11-29  
**Workspace:** `D:/projects/gecx-optimizer`  
**Constraints:** no training; no public push; metrics from existing preds + gold.

---

## 1. `next_step = submit_prior_auth` on test_novel

**Positive class:** gold `next_step == submit_prior_auth`  
**Gold n:** 59 / 205 (`data/sft/test_novel.jsonl`)  
**Accuracy:** correct among those 59 golds  
**Precision / recall:** positive class = `submit_prior_auth` over the full test_novel pred set

| System | Gold n | Correct | Accuracy | Precision | Recall | TP | FP | FN |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Q8_0 (`reports/runC_q8_0_test_novel_preds.jsonl`) | 59 | 56 | 0.9492 | 0.9655 | 0.9492 | 56 | 2 | 3 |
| gemini-3.7-flash / few_shot_d8fix | 59 | 36 | 0.6102 | 1.0000 | 0.6102 | 36 | 0 | 23 |
| gemini-3.5-flash-lite / structured_d8fix | 59 | 55 | 0.9322 | 1.0000 | 0.9322 | 55 | 0 | 4 |

Pred paths:
- `reports/pub/preds/gemini_gemini-3.7-flash_few_shot_d8fix_test_novel_preds.jsonl`
- `reports/pub/preds/gemini_gemini-3.5-flash-lite_structured_d8fix_test_novel_preds.jsonl`

### When wrong on gold `submit_prior_auth` — predicted `next_step` counts

| System | Wrong n | Predicted next_step (counts) |
|---|---:|---|
| Q8_0 | 3 | `provider_review_required` 2; `verify_coverage_with_payer` 1 |
| gemini-3.7-flash / few_shot_d8fix | 23 | `clinic_to_call_back` 23 |
| gemini-3.5-flash-lite / structured_d8fix | 4 | `clinic_to_call_back` 4 |

---

## 2. Exact model IDs + provider (mined)

| Role | Model ID | Provider | Source |
|---|---|---|---|
| Transcript generator (DeepSeek) | `accounts/fireworks/models/deepseek-v4p1-flash` | Fireworks | `config.yaml` `generator`; `data/export/README_gecx_dataset_2071.md`; `results_all.json` `generator_models` (1941/1941) |
| Summarizer (same family; not asked but co-recorded) | `accounts/fireworks/models/deepseek-v4p1-flash` | Fireworks | `config.yaml` `summarizer`; README_gecx_dataset_2071 |
| Blind validator (original acceptance) | `accounts/fireworks/models/gpt-oss-120b` | Fireworks | README_gecx_dataset_2071; per-record `meta.validator_model`; `results_all.json` `validator_models` (1941/1941) |
| Blind re-read (Kimi) | `accounts/fireworks/models/kimi-k3p1-pro` | Fireworks | `reports/blind_reread_consensus.md`; `reports/README_gecx_stable_1782.md`; `reports/quarantine_289_review.md` |
| D10 sweep (appt/cancel → billing drift judge) | **UNKNOWN** (not stored in `_v4_d10_cache.jsonl` / `_v4_d10_results.json`) | Fireworks (inferred from code path) | `gen/fix_stable_v4.ts` calls `chatCompletion` with `model: config.validator.model`. Current `config.yaml` validator is `accounts/fireworks/models/kimi-k3p1-pro` (comment: gpt-oss-120b serverless retired 2026-11-07). No run log writes the model id into D10 artifacts. |

Notes:
- Temperature recorded for generator 0.9, summarizer 0.3, validator 0.0 (`config.yaml` / README). Kimi blind re-read temperature: **UNKNOWN** in dedicated docs (config default 0.0 if same validator block was used).
- Do not confuse original acceptance validator (`gpt-oss-120b` on records) with the later Kimi consensus re-read.

---

## 3. Gemini Pro zero_shot d8fix on test_novel — COMPLETE (205/205 OK)

**Status:** **complete** — run finished **2026-12-01** (EST evening; one probe call, then detached run `workers=2`, no 429s). Significance, PAPER_TABLES, BOTTOM_LINE refreshed.

**Target:** `gemini-3.1-pro-preview` / Google AI (`generativelanguage`), setting `zero_shot` + `system_prompt_d8fix.txt`, `thinkingBudget=128`, split `test_novel` (205).

| Final cache state | Count |
|---|---:|
| OK predictions | **205** / 205 |
| Cached errors / HTTP 429 | **0** |
| Invalid JSON | 0 / 205 |
| Remaining failures | **none** |

History: 2026-11-29 runs reached 23 OK then hit the Tier-1 250/day quota (`HC-0045`); on 2026-12-01 the 7 cached 429s plus 175 uncached items completed. Logs: `reports/pub/gemini_pro_d8fix_resume_attempt3.log` (stderr log empty).

**Pro d8fix test_novel scores (acc / macro-F1):** intent 0.9805 / 0.9812; outcome 0.9561 / 0.9564; next_step 0.9415 / 0.8048; sentiment 0.7415 / 0.7438; disposition_code 0.9415 / 0.9142.

**Q8_0 vs Pro (significance, Q8_0 headline rows):** intent −0.0146 matches; outcome +0.0244 matches; next_step −0.0195 matches; sentiment +0.0585 inconclusive (Holm p=0.073); disposition +0.0098 matches. Per-seed bf16 rows: seed 3407 `worse` than Pro on intent and next_step (Holm p<0.05); seeds 4242/7777 not worse — see `significance_q8_vs_gemini.md`.

Artifacts: preds `reports/pub/preds/gemini_gemini-3.1-pro-preview_zero_shot_d8fix_test_novel_preds.jsonl`; score `reports/pub/scores/gemini_gemini-3.1-pro-preview_zero_shot_d8fix_test_novel_score.json` (the script wrote it without the `_d8fix` token; renamed; the `split` field inside still reads `gemini_zero_shot_test_novel`); cache `reports/pub/cache/gemini-3.1-pro-preview/zero_shot_d8fix/test_novel/`.
