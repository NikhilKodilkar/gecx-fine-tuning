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

## 3. Gemini Pro zero_shot d8fix on test_novel — PENDING (429)

**Status:** **pending** — daily Tier-1 quota hit; significance / PAPER_TABLES / BOTTOM_LINE **not** refreshed for Pro novel.

**Target:** `gemini-3.1-pro-preview` / Google AI (`generativelanguage`), setting `zero_shot` + `system_prompt_d8fix.txt`, `thinkingBudget=128`, split `test_novel` (205).

**Resume attempt (2026-11-29 / 2026-11-30 UTC):** ran resume command once. Progressed from prior ~17 OK cache hits through new live calls, then HTTP 429 at ~30/205 (`HC-0045`).

| Cache state after stop | Count |
|---|---:|
| OK predictions | **23** |
| Cached HTTP 429 | 7 |
| Remaining (no OK cache) | **182** / 205 |

**Blocker (exact):**

> Quota exceeded for metric: generativelanguage.googleapis.com/generate_requests_per_model_per_day, limit: 250, model: gemini-3.1-pro, description: Generate content requests per day limit exceeded on Tier 1.

Stopped process after confirming 429 (avoid multi-hour retry backoff). Log: `reports/pub/gemini_pro_d8fix_resume_attempt2.log`.

Resume after daily quota reset:

```powershell
python -u scripts/phase1_gemini_eval.py --models gemini-3.1-pro-preview --splits test_novel --settings zero_shot --thinking-budget 128 --workers 1 --system-prompt data/sft/system_prompt_d8fix.txt --score
```

Then:

```powershell
python -u scripts/significance_q8_vs_gemini.py
```

(No full preds JSONL; do not fabricate Pro novel rows.)
