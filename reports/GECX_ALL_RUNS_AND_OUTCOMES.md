# GECX Qwen3.5-4B LoRA — all runs and outcomes

**Date reconstructed:** 2026-11-28  
**Repo commit (pipeline + scores + ship pick):** `14ce5c6`  
**Companion writeups:** `reports/GECX_FINETUNE_VS_BASELINE_FINDINGS.md`, `reports/training_summary.md`  
**Numbers below are from score JSONs** (not re-eval’d). Accuracies shown as percent; macro-F1 as decimals.

---

## 1. Overview

| Item | Value |
|---|---|
| Model | `unsloth/Qwen3.5-4B` (bf16) |
| Thinking | **Off** (empty `<think>`; non-empty leaks tracked in summaries) |
| Data | GECX SFT **v4.2** (`data/sft/`) — train 1,302 · val 192 · test_iid 184 · test_novel 205 |
| Train recipe | bf16 LoRA (no QLoRA); targets full-attn + **Gated DeltaNet** + MLP; assistant-only loss; packing off; `max_seq_length=2048`; **3 epochs** for Run B |
| Decode (all scored evals) | Greedy · `max_new_tokens=400` · stop `<\|im_end\|>` · frozen `train/chat_template.jinja` |
| Selection quiz | Fixed **first 64** `val` rows (`val_first64`) |
| Held-out proof | Full `test_iid` (184) and `test_novel` (205) |
| Hardware path | WSL2 + Unsloth; fast path `causal-conv1d` + FLA; peak train VRAM ≈ **9.1 GB** |
| Checkpoints root | `~/gecx-training-checkpoints/` |

**Pipeline scripts (context):** `train/first_test_train.py` / `run_first_test.ps1` → smoke; `train/run_b_pipeline.sh` + `run_b_train.py` → LR/seed; `train/run_run0_baseline.*` → untuned; `train/run_runB_tests.sh` → held-out bf16; `train/run_c_*.sh` / `run_c_export_gguf.py` / `eval_gguf_test_iid.py` / `run_c_select.py` → GGUF; `train/analyze_sentiment_c2.py` → dig.

**Not run in this artifact set:** Gemini frontier comparison (planned in README / study plan; **skipped**). Run A (Mac MLX) is scaffold-only here.

---

## 2. Run inventory

| Run | What | Split scored | n | Status |
|---|---|---|---|---|
| Early 5-step smoke | Toy / incomplete LoRA (no DeltaNet, slow path) | — | — | Documented in `train/STATUS.md` only; no score JSON |
| **first-test** | 150-step smoke LoRA (seed 3407) | val-64 | 64 | Passed; adapter kept |
| **Run 0** | Untuned base (no LoRA) | val-64 | 64 | Done |
| Run 0 | Untuned | test_iid | 184 | Done |
| Run 0 | Untuned | test_novel | 205 | Done (nice-to-have) |
| **Run B sweep** lr=`5e-5` seed=`3407` | 3-epoch LoRA | val-64 | 64 | Done |
| Run B sweep lr=`1e-4` seed=`3407` | 3-epoch LoRA | val-64 | 64 | Done |
| Run B sweep lr=`2e-4` seed=`3407` | 3-epoch LoRA | val-64 | 64 | Best LR in sweep |
| Run B final lr=`2e-4` seed=`3407` | Reuse of sweep adapter | val-64 | 64 | Same scores as sweep 2e-4 |
| **Run B final / winner** lr=`2e-4` seed=`4242` | 3-epoch LoRA | val-64 | 64 | **Winner** |
| Run B winner bf16 | Merged LoRA | test_iid | 184 | Done |
| Run B winner bf16 | Merged LoRA | test_novel | 205 | Done |
| **Run C** Q8_0 GGUF | Export + llama-cpp rescore | test_iid | 184 | **Ship** |
| Run C Q4_K_M GGUF | Export + llama-cpp rescore | test_iid | 184 | Fail ≤1pt rule |
| Nice-to-have dig | Sentiment confusion + C2 | test_iid (winner) | 184 | `runB_sentiment_c2_dig.json` |
| Gemini baseline | Frontier API comparison | — | — | **Skipped** |

**Winner pointer:** `reports/runB_winner.json` → `final_lr2e-4_seed4242`  
**Ship pointer:** `reports/runC_selection.json` → `q8_0`

---

## 3. Per-run outcomes

All scored runs below: **valid JSON 100%**, **think leaks 0**, **invalid_json 0** (from `*_summary.json` / score `invalid_json`).

### 3.1 Val-64 accuracy (%)

| Run | intent | outcome | next_step | sentiment | disposition | C2 invented | next_step\|clear |
|---|---:|---:|---:|---:|---:|---:|---:|
| Run 0 untuned | 82.8 | 89.1 | 60.9 | 73.4 | 42.2 | 4.7% (3/64) | 61.7% (n=60) |
| first-test (150 steps) | 100 | 98.4 | 95.3 | 75.0 | 98.4 | 6.3% (4/64) | 95.0% (n=60) |
| sweep 5e-5 / 3407 | 100 | 98.4 | 98.4 | 75.0 | 98.4 | 6.3% (4/64) | 98.3% (n=60) |
| sweep 1e-4 / 3407 | 100 | 98.4 | 96.9 | 78.1 | 98.4 | 6.3% (4/64) | 96.7% (n=60) |
| sweep 2e-4 / 3407 | 100 | 96.9 | 96.9 | 76.6 | 96.9 | 6.3% (4/64) | 96.7% (n=60) |
| **winner 2e-4 / 4242** | **100** | **100** | **96.9** | **78.1** | **100** | **6.3% (4/64)** | **96.7% (n=60)** |

### 3.2 Val-64 macro-F1

| Run | intent | outcome | next_step | sentiment | disposition | Combo† |
|---|---:|---:|---:|---:|---:|---:|
| Run 0 untuned | 0.517 | 0.840 | 0.405 | 0.737 | 0.193 | — |
| first-test | 1.000 | 0.983 | 0.877 | 0.757 | 0.985 | — |
| sweep 5e-5 / 3407 | 1.000 | 0.827 | 0.969 | 0.756 | 0.922 | 0.898 |
| sweep 1e-4 / 3407 | 1.000 | 0.990 | 0.940 | 0.789 | 0.986 | 0.965 |
| sweep 2e-4 / 3407 | 1.000 | 0.973 | 0.960 | 0.770 | 0.971 | **0.966** |
| **winner 2e-4 / 4242** | **1.000** | **1.000** | **0.960** | **0.794** | **1.000** | **0.980** |

† Combo = average of outcome + next_step macro-F1 (selection metric). Sweep best recorded in `runB_sweep_selection.json` / `runB_sweep_best.txt` as **0.9663**. Winner combo in `runB_winner.json`: **0.97995**.

### 3.3 Held-out: test_iid (n=184)

| Model | intent acc / F1 | outcome acc / F1 | next_step acc / F1 | sentiment acc / F1 | disposition acc / F1 | C2 | next_step\|clear |
|---|---|---|---|---|---|---|---|
| Run 0 untuned | 94.6% / 0.938 | 82.6% / 0.731 | 60.3% / 0.461 | 59.8% / 0.614 | 38.0% / 0.211 | 5.4% (10/184) | 60.6% (n=180) |
| Run B winner bf16 | **99.5% / 0.994** | **96.7% / 0.978** | **90.2% / 0.786** | **75.0% / 0.762** | **96.2% / 0.970** | 6.0% (11/184) | **91.7% (n=180)** |
| Run C Q8_0 | 99.5% / 0.994 | 96.7% / 0.978 | 90.8% / **0.791** | 75.0% / 0.764 | 96.2% / 0.970 | 6.0% (11/184) | 92.2% (n=180) |
| Run C Q4_K_M | 100% / 1.000 | 96.2% / **0.948** | 93.5% / **0.776** | 75.0% / 0.759 | 96.2% / 0.965 | 7.1% (13/184) | 95.0% (n=180) |

### 3.4 Held-out: test_novel (n=205)

| Model | intent acc / F1 | outcome acc / F1 | next_step acc / F1 | sentiment acc / F1 | disposition acc / F1 | C2 | next_step\|clear |
|---|---|---|---|---|---|---|---|
| Run 0 untuned | 75.6% / 0.741 | 82.9% / 0.757 | 40.0% / 0.336 | 69.8% / 0.694 | 42.0% / 0.286 | 2.9% (6/205) | 40.0% (n=205) |
| Run B winner bf16 | **96.1% / 0.963** | **98.0% / 0.985** | **92.2% / 0.755** | **80.0% / 0.799** | **94.6% / 0.941** | 7.3% (15/205) | **92.2% (n=205)** |

C2 invented constraints are **amount**-only across these scores.

---

## 4. Run B selection rationale

1. **LR sweep** on seed **3407**, 3 epochs each: `5e-5`, `1e-4`, `2e-4` (`train/run_b_pipeline.sh`).
2. **Pick LR** by maximizing val-64 combo = `0.5 × (outcome_macro_F1 + next_step_macro_F1)`.
   - Results: `5e-5` → 0.898 · `1e-4` → 0.965 · `2e-4` → **0.966** → best LR **`2e-4`** (`runB_sweep_selection.json`).
3. **Seed retest** at best LR: seed 3407 (reuse sweep) vs seed **4242**.
   - Seed 4242 combo **0.980** > 3407’s 0.966 → **winner** `final_lr2e-4_seed4242` (`runB_winner.json`).
4. **Merge** adapter → `~/gecx-training-checkpoints/runB/final_lr2e-4_seed4242/merged_bf16`.
5. **Held-out proof** on full `test_iid` / `test_novel` (not used for selection).

Val-64 is a **selection / smoke quiz**, not the final exam. Gains vs untuned are largest on **disposition_code** and **next_step**; format was already solved with thinking off.

---

## 5. Run C — GGUF export and ship decision

**Source:** Run B winner merged bf16.  
**Exports** (`reports/runC_exports.json`):

| Method | How | Path | Size |
|---|---|---|---|
| **Q8_0** | Unsloth export | `~/gecx-training-checkpoints/runC/gguf_q8_0_gguf/Qwen3.5-4B.Q8_0.gguf` | **4.29 GB** (4,610,577,344 bytes) |
| **Q4_K_M** | HF→F16 (`convert_hf_to_gguf`) + `llama-quantize` | `~/gecx-training-checkpoints/runC/gguf_q4_k_m_gguf/Qwen3.5-4B.Q4_K_M.gguf` | **2.55 GB** (2,741,242,144 bytes) |

**Rule** (`runC_selection.json`): ship the **smallest** export with macro-F1 loss ≤ **0.01** vs bf16 on **intent / outcome / next_step** (test_iid).

| Field | bf16 F1 | Q8_0 F1 (Δ loss) | Q4_K_M F1 (Δ loss) |
|---|---:|---:|---:|
| intent | 0.9937 | 0.9937 (**0.000**) | 1.000 (−0.006 = better) |
| outcome | 0.9780 | 0.9780 (**0.000**) | 0.9481 (**+0.030** loss) |
| next_step | 0.7859 | 0.7907 (−0.005 = better) | 0.7756 (**+0.010** loss) |

- **Q8_0:** within 1pt on all three → **eligible**.
- **Q4_K_M:** fails rule (outcome −3.0pt F1; next_step ≈ −1.03pt). Accuracy can look fine; **macro-F1** does not.

**Ship candidate: Q8_0.**

---

## 6. Nice-to-haves

### Untuned `test_novel` vs fine-tune

Fine-tune holds up on novel sub-intents (next_step 40% → **92.2%** acc; disposition 42% → **94.6%**). Untuned stays weak on the same fields as on iid. C2 invented share is higher after fine-tune on novel (2.9% → 7.3%), still all amounts.

### Sentiment dig (winner, test_iid)

From `reports/runB_sentiment_c2_dig.json`: accuracy **75%**. Main confusions:

| Gold → Pred | Count |
|---|---:|
| positive → neutral | 20 |
| neutral → positive | 15 |
| negative → neutral | 4 |
| neutral → negative | 4 |
| positive → negative | 2 |
| negative → positive | 1 |

### C2 dig (winner, test_iid)

Invented share **6.0% (11/184)** — **all `amount`**. Fine-tuning did not fix summary amount invention (val-64 and iid rates similar to first-test / slightly above untuned).

---

## 7. Artifact index

### Score / summary / preds (repo `reports/`)

| Artifact | Role |
|---|---|
| `first_test_val64_{preds,score,summary}.json*` | 150-step smoke |
| `run0_baseline_val64_*` | Untuned val-64 |
| `run0_baseline_test_iid_*` | Untuned test_iid |
| `run0_baseline_test_novel_*` | Untuned test_novel |
| `runB_sweep_lr{5e-5,1e-4,2e-4}_seed3407_val64_*` | LR sweep |
| `runB_final_lr2e-4_seed{3407,4242}_val64_*` | Final seeds |
| `runB_sweep_selection.json`, `runB_sweep_best.txt` | Best LR |
| `runB_winner.json` | Winner pointer |
| `runB_winner_test_{iid,novel}_*` | Held-out bf16 |
| `runC_exports.json` | GGUF paths |
| `runC_q8_0_test_iid_*`, `runC_q4_k_m_test_iid_*` | GGUF rescores |
| `runC_selection.json` | Ship pick |
| `runB_sentiment_c2_dig.json` | Sentiment / C2 dig |
| `training_summary.md` | Run B table |
| `GECX_FINETUNE_VS_BASELINE_FINDINGS.md` | Head-to-head narrative |
| `GECX_FINAL_REVIEW_AND_TRAINING.md` | Dataset handoff (v4.2) |

### Checkpoints (WSL home)

| Path | Contents |
|---|---|
| `~/gecx-training-checkpoints/first-test/adapter` | Smoke LoRA |
| `~/gecx-training-checkpoints/runB/sweep_lr*_seed3407/adapter` | Sweep adapters |
| `~/gecx-training-checkpoints/runB/final_lr2e-4_seed4242/adapter` | **Winner LoRA** |
| `~/gecx-training-checkpoints/runB/final_lr2e-4_seed4242/merged_bf16` | Merged bf16 |
| `~/gecx-training-checkpoints/runC/gguf_q8_0_gguf/Qwen3.5-4B.Q8_0.gguf` | **Ship GGUF** |
| `~/gecx-training-checkpoints/runC/gguf_q4_k_m_gguf/Qwen3.5-4B.Q4_K_M.gguf` | Rejected quant |

### Git

| Ref | Note |
|---|---|
| **`14ce5c6`** | “Add Run B/C training pipeline, scores, and GGUF ship pick (Q8_0).” |
| `1c44f83` | Training-ready GECX v4.2 SFT / disposition fix |

---

## 8. Bottom line

| Question | Answer |
|---|---|
| Did LoRA fine-tuning work vs untuned? | **Yes** — large gains on next_step and disposition (val-64, test_iid, test_novel). |
| Was JSON / thinking the bottleneck? | **No** — 100% valid JSON and 0 think leaks for untuned and fine-tuned with thinking off. |
| What shipped? | **Q8_0 GGUF** from winner `final_lr2e-4_seed4242` (Q4 fails ≤1pt F1 on outcome). |
| Soft spots still open? | Sentiment (~75% iid); C2 invented **amounts** (~6% iid, ~7% novel). |
| What’s left from the original study plan? | **Gemini** frontier comparison (cost/quality gap) — **skipped**. Optional: Gemma second model, learning-curve sweeps, serving latency/cost pack. |

**Headline deltas (winner bf16 vs Run 0):**  
- test_iid next_step **60.3% → 90.2%**; disposition **38.0% → 96.2%**  
- test_novel next_step **40.0% → 92.2%**; disposition **42.0% → 94.6%**
