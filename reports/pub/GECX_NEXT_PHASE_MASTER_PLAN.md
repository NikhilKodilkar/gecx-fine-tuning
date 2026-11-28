# GECX: next phase master plan (fixes → frontier → real calls → paper)

**Starting point:** repo commit `14ce5c6`. Winner `final_lr2e-4_seed4242` (merged bf16), ship model **Q8_0 GGUF**, data v4.2 (`data/sft/`: train 1,302 · val 192 · test_iid 184 · test_novel 205).
**This file supersedes** `GECX_PUBLICATION_GAPS_PLAN.md` for ordering. Detailed steps for the real-call test are in `GECX_CALLCENTEREN_REAL_CALLS_TEST.md` (follow it for Phase 5).
**Outputs:** `reports/pub/*` + `reports/pub/PAPER_TABLES.md`
**Date:** 2026-11-28

---

## Ground rules (every phase)

1. **Identical setup across models:** same `system_prompt.txt`, `label_schema.json`, frozen chat template, test files, `eval/score.py`, greedy decoding, `max_new_tokens=400`.
2. **Frontier models = evaluation only.** Never use their outputs for training labels, data selection, few-shot pools or tuning our prompts/hyperparameters. State this in `reports/pub/README.md`.
3. **Paid personal API accounts** (not Miratech or client projects). Record model IDs, versions and run dates.
4. **No tuning on test sets.** All choices on `val`.
5. **Cache every model output** (`reports/pub/cache/<model>/<split>/<id>.json`) so reruns are free.
6. **Every report starts with a 3-line summary**: what ran, the headline number, the main caveat.
7. **CallCenterEN is test-only** (CC BY-NC 4.0): never train on it, never commit its transcripts.

---

## Phase overview

| Phase | What | Needs Nikhil? | Blocks |
|---|---|---|---|
| **0** | Two must-fix checks + scoring upgrades | No | **DONE** — see `phase0_summary.md` |
| **1** | Frontier baselines (Gemini + 1 more) | API keys, choice of 2nd provider | Phase 2 cost table, paper |
| **2** | Cost and latency | API keys | Paper |
| **3** | Seeds + confidence intervals | No | Paper |
| **4** | Data-cleaning ablation (v1 vs. v4 labels) | No | Paper |
| **5** | Real calls: CallCenterEN (100 calls) | **Yes: blind labelling (~3 h)** | Paper |
| **6** | Human agreement check (100 test calls) | **Yes: blind labelling (~3 h)** | Paper |
| **7** | Role-played clinic calls (60) | **Yes: recordings with volunteers** | Paper |
| **8** | Paper tables and figures | No | — |

Phases 1–4 can run in parallel after Phase 0. Phases 5–7 wait on Nikhil's labelling and recordings; Cursor prepares everything up to that point.

---

## Phase 0: must-fix checks and scoring upgrades

### 0.1 Validate the invented-amount check (C2) — MUST FIX
**Problem:** reports show ~6% "invented amounts" for the fine-tuned model, even though training summaries were cleaned of invented values. The current check is also amount-only.

Steps:
1. **Self-test:** run the current C2 check with the **gold summaries as predictions** on `val`, `test_iid` and `test_novel`. Expected: 0%.
2. If the self-test flags any gold summaries, the check is wrong (likely spoken amounts like "a hundred and seven dollars", "$107.00" vs "$107", or amounts said in the call but phrased differently). List every flagged gold case in `reports/pub/c2_selftest.md` with the transcript excerpt.
3. **Replace the check with C2-full:** reuse `said()` from `scripts/audit_stable.py` (spoken numbers, spoken dates, "Dr. X", short payer names). Check **medication, payer, provider, amount, date and clinic** values from `scenario.constraints` (look up by ID in the v4.2 stable file).
4. Self-test C2-full on gold → must be **0%**. Add an injected-error test (insert a fake payer into 5 gold summaries) → must flag all 5.
5. Rescore **all existing prediction files** (Run 0, Run B winner, Run C Q8_0/Q4_K_M, both test sets) with C2-full. Don't re-run the models; only re-score.
6. Write `reports/pub/c2_full.md`:
   - before/after rates per model and split, by field (amount, medication, payer, provider, date, clinic)
   - 10 real examples of invented values (if any remain), with call IDs
   - **conclusion:** is invented-detail a real problem (rate > 2%) or was it a scoring artefact?

**Done when:** gold self-test = 0%, injected test = 5/5, all models rescored, conclusion written.

### 0.2 Check the test_novel next-step result — MUST CHECK
**Problem:** test_novel next-step accuracy (92.2%) is higher than test_iid (90.2%), although 22 test_novel calls use `resubmit_claim_to_insurance`, which has only 2 training examples.

Steps:
1. Per-label next-step table for test_novel (winner bf16, Q8_0, Run 0): count, correct, precision, recall, F1.
2. For `resubmit_claim_to_insurance` specifically: what did the model predict on each of the 22 calls? List them.
3. **Leakage check for test_novel vs. train:** same `template_id`? same (intent, sub_intent, difficulty)? same sub-intent? TF-IDF 3-gram near-duplicates (> 0.5) between any test_novel and train transcript? Report counts (all should be 0, except the known 2 train examples of the label).
4. Report test_novel next-step macro-F1 **with and without** labels that have fewer than 5 train examples (this was Fix 3 in v4.2; implement it if missing).
5. Write `reports/pub/test_novel_check.md` with a one-paragraph conclusion: real generalisation, or a scoring/leakage problem? If leakage is found, **stop and report** before Phase 1.

### 0.3 Scoring upgrades (do in the same pass)
1. **Per-label tables** for `next_step`, `outcome` and `sentiment` in every score report (count, precision, recall, F1), with low-support labels (< 20 train examples) flagged.
2. **Disposition consistency:** share of outputs where `disposition_code` matches the predicted intent + outcome. Should be ~100%.
3. **Bootstrap 95% intervals** (1,000 resamples) for every field's accuracy and macro-F1, and a **paired bootstrap** comparison function (model A vs. model B on the same examples).

### 0.4 Second seed on the test sets
Score the existing `final_lr2e-4_seed3407` adapter (merged) on `test_iid` and `test_novel`. Report both seeds side by side. No retraining.

**Phase 0 output:** `reports/pub/phase0_summary.md` — updated headline numbers after the fixes, and a list of anything that changed.

**Phase 0 status (2026-11-28): DONE.** All done-when checks passed. Do not re-run models or re-score unless an artifact is missing.

---

## Phase 1: frontier baselines

### 1.1 Models
- **Gemini:** current flagship and current fast/cheap tier. Record exact model IDs.
- **Second provider:** Nikhil to choose (default: a flagship model from a different provider). Check that provider's terms for the "no building competing models" rule; same evaluation-only use.

### 1.2 Settings (each model)
| Setting | Description |
|---|---|
| Zero-shot | System prompt + label schema (as text) + transcript |
| Few-shot | Same + 5 fixed examples from **train** (one per intent), IDs saved once in `pub/fewshot_ids.json` |
| Structured output | The API's JSON-schema / structured-output mode with `label_schema.json` |
| Thinking | Off/minimal by default. If the model has a thinking level, also run its default; report both |

### 1.3 Data
`test_iid` (184), `test_novel` (205); later the CallCenterEN set (Phase 5) and role-play set (Phase 7).

### 1.4 Robustness
- Retry with backoff on rate limits/errors; log failures; **never silently drop** a call (a failed call counts as invalid output).
- Record input/output tokens and latency per call (feeds Phase 2).

### 1.5 Report: `reports/pub/frontier.md`
One table per test set: every model × setting, plus Run 0, the bf16 winner and Q8_0. All fields (accuracy + macro-F1 with 95% intervals), invalid-JSON rate, C2-full rate. Paired tests: Q8_0 vs. each frontier setting per field. Claim "beats" or "matches" only per the decision rules in section 8.

---

## Phase 2: cost and latency

### 2.1 Our model (4090)
- Serve Q8_0 GGUF with llama.cpp (and the merged bf16 with a Qwen3.5-capable vLLM, if available).
- On `test_iid`, 3 runs each:
  - batch 1: median and p95 latency per call, time to first token, output tokens/s
  - throughput at concurrency 8 / 16 / 32: calls per minute
  - peak VRAM
- **Cost per 1,000 calls:**
  1. Owned GPU: power draw × time × local electricity rate, plus amortised hardware (write down the assumptions).
  2. Rented GPU: current hourly price of a comparable cloud GPU (source + date) × time.

### 2.2 Frontier APIs
From Phase 1 logs: tokens per call, median and p95 latency. Cost per 1,000 calls = tokens × **current published price** (link + date checked).

### 2.3 Report: `reports/pub/cost_latency.md`
One table: model, setting, macro-F1 (outcome, next_step), median/p95 latency, cost per 1,000 calls. Plus **Figure 1:** macro-F1 vs. cost per 1,000 calls (log scale), one point per model × setting.

---

## Phase 3: seeds and confidence intervals

1. Train **one more seed** (e.g. 7777) with the exact winner config (lr 2e-4, 3 epochs). Now 3 seeds: 3407, 4242, 7777.
2. Score all 3 (merged bf16) on `test_iid` and `test_novel`.
3. Report mean ± standard deviation per field, plus the 95% bootstrap intervals for the shipped model.
4. Note in the report that 4242 was selected on val-64; the 3-seed mean is the number to quote.
5. Report: `reports/pub/seeds_ci.md`.

---

## Phase 4: data-cleaning ablation (v1 vs. v4 labels)

**Question:** how much of the gain comes from fixing the labels?

1. Build `data/sft_v1/` from `gecx_stable_1782.jsonl` (v1 labels: original next step, sentiment and summary; no `next_step_clear`), restricted to the **same training IDs** as v4.2 train (intersection; report the count). Same transcripts, same format; the system prompt changes only to drop fields v1 lacks.
2. Train with the **identical** winner config and the same 3 seeds as Phase 3.
3. Score both on the **v4.2 test labels**, using shared fields only (`intent`, `outcome`, `next_step`, `sentiment`, summary checks).
4. Also report: share of predictions that are `clarify_with_patient`, and the C2-full rate (the two problems the cleanup fixed).
5. Report: `reports/pub/ablation_v1_v4.md` — v1 vs. v4 table (mean ± std over seeds, with paired tests), plus 5 example calls where the two models disagree.

---

## Phase 5: real calls (CallCenterEN)

Follow `GECX_CALLCENTEREN_REAL_CALLS_TEST.md`. Summary:

1. Download from Hugging Face (`AIxBlock/92k-real-world-call-center-scripts-english`), record the commit hash, build an inventory by domain/direction, parse robustly, map speakers to `Agent:`/`Caller:`, keep redaction tags.
2. Sample **100 inbound calls** (seeded): 60 healthcare calls matching our intents (keyword filter, no LLM selection), 25 insurance/billing, 15 out of scope; stratified by length (≤2,048 / 2,049–4,000 / 4,001–6,000 tokens).
3. **Nikhil labels blind** (no model outputs), plus `in_scope`; re-labels 20 for self-agreement.
4. Run: Run 0, bf16 winner, Q8_0, both frontier providers × settings (few-shot examples from our train set only).
5. Score per field, by bucket and length; C2-style invented details + redaction leaks; 30 summaries hand-checked by Nikhil.
6. `reports/pub/callcenteren.md` answers Q1–Q9 from that file using its decision rules, with error analysis and recommendations for the next generation run.

**Cursor prepares everything up to step 3, then waits for Nikhil's labels.**

---

## Phase 6: human agreement check

1. `scripts/make_human_sheet.py`: 100 calls (50 `test_iid` + 50 `test_novel`, stratified by intent), transcript only.
2. Nikhil labels intent, outcome, next step, `next_step_clear` and sentiment using the label guide, blind.
3. `scripts/score_human.py`: agreement Nikhil vs. gold and Nikhil vs. Q8_0, per field (accuracy + Cohen's kappa).
4. Sentiment focus: a 3×3 confusion matrix for Nikhil vs. gold. If positive ↔ neutral disagreement is high for humans too, report sentiment results against that ceiling and propose a clearer rule (no relabelling in this phase).
5. Report: `reports/pub/human_agreement.md`.

---

## Phase 7: role-played clinic calls

1. `pub/roleplay/cards/*.md`: **60 call cards** (~10 per intent, spread across difficulties): intent, situation, 3–5 facts, how the call should end. Scenario types only; no transcripts copied from the dataset. Invented names and fake DOBs.
2. Nikhil + 2–4 volunteers record the calls (improvised wording, varied accents), with written consent to record.
3. Speech-to-text (Whisper large-v3 locally) → `Agent:`/`Caller:` transcript → `data/pub/roleplay_60.jsonl`.
4. Nikhil labels blind.
5. Run and score the same model set as Phase 5.
6. Report: `reports/pub/roleplay.md`. Cite PriMock57 (mock primary-care consultations, ACL 2022) as precedent for acted medical data.

**Cursor prepares the cards, recording checklist, consent text and STT pipeline; recordings wait on Nikhil.**

---

## Phase 8: paper tables (`reports/pub/PAPER_TABLES.md`)

| Table | Content | Source |
|---|---|---|
| T1 | Dataset: split/intent/label counts; v1 → v4 audit change counts | data + audit reports |
| T2 | Main results: Run 0, fine-tuned (3-seed mean ± std), Q8_0, frontier models × settings on `test_iid` and `test_novel`, with 95% intervals | Phases 0, 1, 3 |
| T3 | Data-cleaning ablation v1 vs. v4 | Phase 4 |
| T4 | Cost and latency | Phase 2 |
| T5a | Role-play clinic calls | Phase 7 |
| T5b | CallCenterEN real calls (by bucket) + synthetic→real gap | Phase 5 |
| T6 | Human agreement (ceiling) | Phase 6 |
| T7 | Quantization: bf16 vs. Q8_0 vs. Q4_K_M | Run C (rescored in Phase 0) |
| T8 | Summary faithfulness: C2-full rates, all models | Phases 0, 1, 5 |
| Fig 1 | macro-F1 vs. cost per 1,000 calls | Phase 2 |
| Fig 2 | Per-field synthetic→real gap | Phase 5 |

Each table cites its report file and commit hash.

---

## Decision rules for claims (all phases)

| Claim | Allowed only if |
|---|---|
| "Fine-tuning improves X" | 95% interval of (fine-tuned − untuned) excludes 0 |
| "Matches frontier model on X" | Difference within ±3 points and the paired test is not significant |
| "Beats frontier model on X" | Better, and the paired test is significant; always shown with cost per 1,000 calls |
| "X transfers to real calls" | Gap (test_iid − CallCenterEN bucket A) ≤ 10 points |
| "Invented details are a problem" | C2-full rate > 2% after the Phase 0 fix |
| "Sentiment is near the ceiling" | Model within 5 points of Nikhil-vs-gold agreement |

Small samples (e.g. 60 real calls) can't show differences under ~8–10 points. Say so rather than claiming small wins.

---

## Done when

| Check | Target |
|---|---|
| C2 gold self-test / injected test | 0% / 5 of 5 |
| test_novel check | Conclusion written; leakage 0 |
| Per-label tables + intervals in all reports | Yes |
| Frontier results | 2 providers × zero-shot / few-shot / structured, both test sets, cached |
| Cost/latency | Q8_0 measured; API costs with dated price links; Fig 1 |
| Seeds | 3 seeds, mean ± std |
| Ablation | v1 vs. v4, same config and seeds |
| CallCenterEN | 100 calls labelled; report answers Q1–Q9 |
| Human agreement | 100 calls; kappa per field |
| Role-play | 60 calls recorded, transcribed, labelled, scored |
| `PAPER_TABLES.md` | All tables filled and linked |
| Frontier outputs used in training | None (stated in README) |
