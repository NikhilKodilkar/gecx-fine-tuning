**What ran:** Phase 0 end-to-end (C2-full, test_novel leakage, scoring upgrades, seed 3407).
**Headline:** C2-full invented share dropped to **0%** (was ~6%–6% under naive amount-only); leakage STOP_FLAG=**False**.
**Caveat:** Run C has no test_novel preds; second frontier provider still needs Nikhil; Phase 3 still needs a third seed.

## Done-when checklist

| Check | Status |
|---|---|
| C2 gold self-test = 0% | **PASS** |
| Injected fake payer 5/5 | **PASS** (5/5) |
| All existing preds rescored with C2-full | **PASS** (Run C novel missing) |
| test_novel leakage STOP_FLAG | **PASS** (False / no leakage) |
| Per-label tables + bootstrap 95% CI | **PASS** (wired in `eval/score.py`) |
| Disposition consistency | **PASS** (~100% on scored models) |
| Paired bootstrap helper | **PASS** (`eval/paired_bootstrap.py`) |
| Second seed 3407 scored on both test sets | **PASS** |

## Headline numbers that changed

| Metric | Before | After |
|---|---:|---:|
| Winner C2 invented (test_iid) | 5.98% (naive amount-only) | 0.00% (C2-full) |
| Winner C2 invented (test_novel) | 5.85% | 0.00% |
| Invented-detail claim | Soft spot (~6%) | **Scoring artefact** (≤2% rule → not a problem) |

## Seeds side-by-side (merged bf16 greedy)

4242 = selected winner on val-64. 3407 = other final seed. Values are accuracy / macro-F1 with 95% bootstrap CI where available.

### test_iid

| Field | seed4242 (winner) | seed3407 |
|---|---|---|
| intent | 0.995 [0.984-1.000] / 0.994 [0.979-1.000] | 1.000 [1.000-1.000] / 1.000 [1.000-1.000] |
| outcome | 0.967 [0.940-0.989] / 0.978 [0.958-0.994] | 0.973 [0.946-0.995] / 0.982 [0.965-0.997] |
| next_step | 0.902 [0.859-0.940] / 0.786 [0.712-0.885] | 0.918 [0.880-0.957] / 0.773 [0.731-0.887] |
| sentiment | 0.750 [0.679-0.810] / 0.762 [0.699-0.818] | 0.750 [0.685-0.810] / 0.768 [0.706-0.826] |
| disposition_code | 0.962 [0.929-0.984] / 0.970 [0.939-0.989] | 0.973 [0.946-0.995] / 0.982 [0.959-0.995] |
| C2-full invented | 0.00% | 0.00% |
| disposition consistency | 100.00% | 100.00% |

### test_novel

| Field | seed4242 (winner) | seed3407 |
|---|---|---|
| intent | 0.961 [0.932-0.985] / 0.963 [0.937-0.985] | 0.932 [0.893-0.961] / 0.934 [0.900-0.964] |
| outcome | 0.981 [0.961-0.995] / 0.985 [0.969-0.997] | 0.976 [0.956-0.995] / 0.980 [0.960-0.995] |
| next_step | 0.922 [0.883-0.956] / 0.754 [0.670-0.845] | 0.873 [0.829-0.912] / 0.681 [0.606-0.832] |
| sentiment | 0.800 [0.746-0.854] / 0.799 [0.742-0.849] | 0.776 [0.722-0.829] / 0.770 [0.713-0.822] |
| disposition_code | 0.946 [0.912-0.976] / 0.941 [0.886-0.972] | 0.912 [0.868-0.946] / 0.919 [0.854-0.951] |
| next_step macroF1 excl train&lt;5 | 0.7356 | 0.6587 |
| C2-full invented | 0.00% | 0.00% |

## test_novel check

No template_id or TF-IDF>0.5 transcript leakage. Winner held-out label accuracy 22/22. High test_novel next-step is consistent with real generalisation across novel sub-intents rather than train/test transcript leakage (shared taxonomy combo overlap is expected).

**STOP_FLAG:** `False`

## Files written

- `reports/pub/c2_full.md`
- `reports/pub/c2_full_rescored.json`
- `reports/pub/c2_injection.json`
- `reports/pub/c2_selftest.json`
- `reports/pub/c2_selftest.md`
- `reports/pub/cache/.gitkeep`
- `reports/pub/fewshot_ids.json`
- `reports/pub/gemini_models.md`
- `reports/pub/gemini_smoke.json`
- `reports/pub/phase0_summary.md`
- `reports/pub/README.md`
- `reports/pub/scores/run0_baseline_test_iid_score.json`
- `reports/pub/scores/run0_baseline_test_novel_score.json`
- `reports/pub/scores/runB_seed3407_test_iid_score.json`
- `reports/pub/scores/runB_winner_test_iid_score.json`
- `reports/pub/scores/runB_winner_test_novel_score.json`
- `reports/pub/scores/runC_q4_k_m_test_iid_score.json`
- `reports/pub/scores/runC_q8_0_test_iid_score.json`
- `reports/pub/test_novel_check.json`
- `reports/pub/test_novel_check.md`

Also updated/rescored under `reports/*_score.json` and seed3407 preds.

## Still needs Nikhil (later phases)

- **Phase 1:** enable **paid** Gemini billing (key is Free Tier — 20 req/day hit); choose second frontier provider.
- **Phase 5:** blind label CallCenterEN (~3 h).
- **Phase 6:** blind label 100 human-agreement calls (~3 h).
- **Phase 7:** record 60 role-play calls with volunteers.
- **Phase 3:** approve third seed (e.g. 7777) training when ready.
