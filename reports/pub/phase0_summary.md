**What ran:** Phase 0 must-fix checks (C2-full + test_novel leakage), scoring upgrades, and seed3407 test scoring — no model re-runs.
**Headline:** Winner (seed4242) next_step = **0.9022** iid / **0.922** novel; C2-full invented = **0%** on all rescored winner/run0/Q8/Q4 preds; leakage **STOP_FLAG=NO**.
**Caveat:** Pre-Phase-0 ~6% “invented amounts” was a **scoring artefact** under amount-only naive; seed3407 novel still shows **7.3%** C2-full amount flags (15/205) — seed variance, not a checker false-positive on gold.


# Phase 0 summary — DONE

**Status:** Phase 0 complete (2026-11-28).  
**Do not re-run models or re-score** unless a listed artifact is missing.  
**Phase 1:** Gemini smoke already passed (`gemini_smoke.json`); full frontier eval is **ready** — not started here.

---

## Updated headline numbers (after fixes)

### Winner `final_lr2e-4_seed4242` (bf16)

| Split | next_step acc | outcome acc | intent acc | C2-full invented | disposition consistency |
|---|---:|---:|---:|---:|---:|
| test_iid (184) | **0.9022** | 0.9674 | 0.9946 | **0.00%** (0/184) | 1.000 |
| test_novel (205) | **0.9220** | 0.9805 | 0.9610 | **0.00%** (0/205) | 1.000 |

Novel next_step macro-F1: 0.7545 (all) / 0.7356 (excl. train&lt;5). Held-out `resubmit_claim_to_insurance`: **22/22** correct.

### Seed comparison (merged bf16, same score.py)

| Seed | test_iid next_step | test_novel next_step | iid C2-full | novel C2-full |
|---|---:|---:|---:|---:|
| **4242** (winner) | 0.9022 | **0.9220** | 0.00% | **0.00%** |
| **3407** | **0.9185** | 0.8732 | 0.00% | **7.32%** (15/205, amount only) |

Verified against:
- `reports/pub/scores/runB_winner_test_{iid,novel}_score.json`
- `reports/runB_seed3407_test_{iid,novel}_score.json`

### C2-full vs amount-only naive (rescored existing preds)

| Model / split | Before (amount-only) | After (C2-full) |
|---|---:|---:|
| run0 test_iid | 4.89% | **0.00%** |
| run0 test_novel | 2.93% | **0.00%** |
| winner test_iid | 5.98% | **0.00%** |
| winner test_novel | 5.85% | **0.00%** |
| Q8_0 test_iid | 5.98% | **0.00%** |
| Q4_K_M test_iid | 7.07% | **0.00%** |

Run C novel preds were not on disk — not rescored (documented in `c2_full.md`).

### Gold C2 self-test / injection

| Check | Result |
|---|---|
| Gold-as-pred C2-full on val / test_iid / test_novel | **0%** / **0%** / **0%** |
| Amount-only naive on gold (same splits) | ~6.8–7.1% (false positives — spoken/$ phrasing) |
| Injected fake payer into 5 gold summaries | **5/5** flagged (PASS) |

---

## What changed vs pre-Phase-0 findings

1. **Invented-detail rate:** Pre-Phase-0 reports cited ~6% invented amounts on the fine-tuned model. Under **C2-full** (`said()` + medication/payer/provider/amount/date/clinic), winner/run0/Q8/Q4 rates fall to **0%**. Conclusion: **scoring artefact** (peak share ≤ 2% threshold), not a real invented-detail problem on those preds.
2. **Checker validity:** Amount-only naive falsely flags gold (~7%); C2-full gold self-test is clean; injection test passes 5/5.
3. **test_novel 92.2%:** Not leakage. template_id overlap = 0; TF-IDF&gt;0.5 near-dupes = 0; STOP_FLAG = **NO**. Held-out label 22/22 correct. High novel next_step is consistent with real generalisation across novel sub-intents.
4. **Scoring upgrades in `eval/score.py`:** bootstrap 95% CIs, per-label tables (next_step / outcome / sentiment), disposition consistency, `paired_bootstrap` helper — present in rescored JSONs.
5. **Second seed:** seed3407 scored on both test splits without retraining. iid next_step slightly higher than 4242 (0.9185 vs 0.9022); novel lower (0.8732 vs 0.922). seed3407 novel retains **15 amount** C2-full flags — seed-specific residual, not a gold-checker failure.
6. **Phase 1 readiness:** Gemini model IDs recorded; smoke call OK (`gemini-3.5-flash-lite`, HTTP 200). Full Gemini eval **not** run in Phase 0.

---

## Done-when checklist

| # | Criterion | Status |
|---|---|---|
| 0.1a | Gold C2-full self-test = 0% on val / test_iid / test_novel | **PASS** |
| 0.1b | Injected fake-payer test = 5/5 | **PASS** |
| 0.1c | Existing preds rescored with C2-full (Run 0, winner, Q8_0, Q4_K_M; Run C novel missing) | **PASS** (caveat: no Run C novel preds) |
| 0.1d | `c2_full.md` written with before/after + conclusion | **PASS** — artefact |
| 0.2a | Per-label next_step + held-out label dump in `test_novel_check.md` | **PASS** |
| 0.2b | Leakage checks (template_id / TF-IDF&gt;0.5) = 0; STOP_FLAG = NO | **PASS** |
| 0.2c | Macro-F1 with/without train&lt;5 labels reported | **PASS** |
| 0.3 | Per-label + disposition consistency + bootstrap (+ paired_bootstrap fn) in `eval/score.py` | **PASS** |
| 0.4 | seed3407 scored on test_iid + test_novel; side-by-side numbers | **PASS** |
| 0.out | This `phase0_summary.md` written | **PASS** |

**Phase 0 overall: DONE.**

---

## Pointers

| Artifact | Path |
|---|---|
| C2-full rescore report | `reports/pub/c2_full.md` |
| C2 self-test | `reports/pub/c2_selftest.md` / `c2_selftest.json` |
| C2 injection | `reports/pub/c2_injection.json` |
| test_novel / leakage | `reports/pub/test_novel_check.md` / `test_novel_check.json` |
| Rescored winner / run0 / Run C scores | `reports/pub/scores/` |
| seed3407 iid score | `reports/runB_seed3407_test_iid_score.json` |
| seed3407 novel score | `reports/runB_seed3407_test_novel_score.json` |
| Master plan | `reports/pub/GECX_NEXT_PHASE_MASTER_PLAN.md` |
| Gemini smoke (Phase 1 ready) | `reports/pub/gemini_smoke.json`, `gemini_models.md` |

---

## Phase 1 note (not started)

Gemini smoke passed; model IDs frozen in `gemini_models.md`. Full frontier eval (zero-shot / few-shot / structured / thinking variants on test_iid + test_novel) is **ready to run** when requested — do not start automatically.
