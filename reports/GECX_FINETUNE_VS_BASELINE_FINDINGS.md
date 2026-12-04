# GECX findings: fine-tuned Qwen3.5-4B vs untuned baseline

**Date:** 2026-11-27  
**Model family:** `unsloth/Qwen3.5-4B` (bf16, thinking off)  
**Data:** GECX SFT v4.2 (`data/sft/`)  
**Decode:** greedy, `max_new_tokens=400`, stop on `<|im_end|>`, frozen `train/chat_template.jinja`

---

## What was compared

| Run | What it is |
|---|---|
| **Run 0** | Untuned base model (no LoRA) |
| **Run B winner** | Fine-tuned LoRA, **lr=2e-4**, **seed=4242**, 3 epochs on 1,302 train rows |

**Artifacts**
- Fine-tune adapter: `~/gecx-training-checkpoints/runB/final_lr2e-4_seed4242/adapter`
- Merged bf16: `~/gecx-training-checkpoints/runB/final_lr2e-4_seed4242/merged_bf16`
- Score JSONs: `reports/run0_baseline_*.json`, `reports/runB_final_lr2e-4_seed4242_val64_score.json`

Primary early quiz: **same first 64 `val` examples** (used during LR/seed selection).  
**Held-out proof (scored):** fine-tuned + untuned on **`test_iid`** (184) and **`test_novel`** (205); Run C GGUF rescore of fine-tuned `test_iid`.

---

## Headline

Fine-tuning **clearly beats** the untuned model on the shared val-64 quiz, especially on **next_step** and **disposition_code**. Both models already produce valid JSON with thinking off; the gain is in **label quality**, not format.

---

## Val-64 head-to-head (n=64)

### Accuracy

| Field | Untuned (Run 0) | Fine-tuned (Run B) | Δ |
|---|---|---|---|
| intent | 82.8% | **100%** | +17.2 |
| outcome | 89.1% | **100%** | +10.9 |
| next_step | 60.9% | **96.9%** | +36.0 |
| sentiment | 73.4% | **78.1%** | +4.7 |
| disposition_code | 42.2% | **100%** | +57.8 |

### Macro-F1

| Field | Untuned (Run 0) | Fine-tuned (Run B) |
|---|---|---|
| intent | 0.517 | **1.000** |
| outcome | 0.840 | **1.000** |
| next_step | 0.405 | **0.960** |
| sentiment | 0.737 | **0.794** |
| disposition_code | 0.193 | **1.000** |

### Format / safety guards

| Check | Untuned | Fine-tuned |
|---|---|---|
| Valid JSON rate | 100% (64/64) | 100% (64/64) |
| Non-empty `<think>` leaks | 0 | 0 |
| Invalid JSON (score.py) | 0 | 0 |
| Summary C2 invented-constraint rate | 4.7% (3/64) | 6.3% (4/64) |

**next_step when gold `next_step_clear=true`:** untuned 61.7% (n=60) → fine-tuned 96.7%.

---

## Where fine-tuning helped most

1. **disposition_code** — largest jump (42% → 100% accuracy). Untuned often fails the `PREFIX_OUTCOME` pattern even when intent/outcome are partly right.  
2. **next_step** — second largest jump (61% → 97%). This is the main operational label.  
3. **intent / outcome** — already decent untuned; fine-tune pushes them to perfect on this 64-slice.  
4. **sentiment** — only a small gain; still the weakest field after fine-tuning.

## Where problems remain

- **Sentiment** (~78% after fine-tune on val-64) — least improved.  
- **C2 summary invention** (mostly **amounts**) — fine-tune did **not** fix this; rate is similar or slightly worse on this slice (4.7% → 6.3%).  
- Val-64 is a **selection / smoke quiz**, not the final exam (`test_iid` / `test_novel`).

---

## Held-out proof: `test_iid` (n=184)

| Field | Untuned acc | Fine-tuned acc | Untuned F1 | Fine-tuned F1 |
|---|---|---|---|---|
| intent | 94.6% | **99.5%** | 0.938 | **0.994** |
| outcome | 82.6% | **96.7%** | 0.731 | **0.978** |
| next_step | 60.3% | **90.2%** | 0.461 | **0.786** |
| sentiment | 59.8% | **75.0%** | 0.614 | **0.762** |
| disposition_code | 38.0% | **96.2%** | 0.211 | **0.970** |

- Fine-tuned: valid JSON 100%, think leaks 0; next_step when clear **91.7%** (n=180)  
- C2 invented: untuned 5.4% (10/184) · fine-tuned 6.0% (11/184)

## Held-out proof: `test_novel` (n=205)

| Field | Untuned acc | Fine-tuned acc | Untuned F1 | Fine-tuned F1 |
|---|---|---|---|---|
| intent | 75.6% | **96.1%** | 0.741 | **0.963** |
| outcome | 82.9% | **98.0%** | 0.757 | **0.985** |
| next_step | 40.0% | **92.2%** | 0.336 | **0.755** |
| sentiment | 69.8% | **80.0%** | 0.694 | **0.799** |
| disposition_code | 42.0% | **94.6%** | 0.286 | **0.941** |

- Both: valid JSON 100%, think leaks 0  
- Fine-tuned next_step when clear **92.2%**; C2 invented: untuned 2.9% (6/205) · fine-tuned 7.3% (15/205)

Novel fine-tune holds up well vs iid. Untuned is weak on next_step/disposition on novel (same pattern as iid).

---

## Run C: GGUF export + ship pick (`test_iid`)

Exported Run B winner merged bf16 → **Q8_0** (Unsloth, **4.29 GB** / 4,610,577,344 bytes) and **Q4_K_M** (HF→F16→llama-quantize, **2.55 GB** / 2,741,242,144 bytes). Re-scored full `test_iid` (n=184) via llama-cpp-python. Both GGUFs: valid JSON 100%, think leaks 0.

| Field | bf16 F1 | Q8_0 F1 (Δ) | Q4_K_M F1 (Δ) |
|---|---|---|---|
| intent | 0.994 | **0.994 (0.000)** | 1.000 (−0.006) |
| outcome | 0.978 | **0.978 (0.000)** | 0.948 (+0.030 loss) |
| next_step | 0.786 | **0.791 (−0.005)** | 0.776 (+0.010 loss) |

Rule: ship smallest export with macro-F1 loss ≤ 0.01 on intent / outcome / next_step vs bf16.

- **Q8_0:** within 1pt on all three (matches bf16 on intent/outcome; next_step slightly better).  
- **Q4_K_M:** fails the rule (outcome −3.0pt F1; next_step −1.03pt). Accuracy looks fine, but outcome macro-F1 drops.

**Ship candidate: `Q8_0`** (`reports/runC_selection.json`).

Untuned novel baseline confirmed in this bundle: `reports/run0_baseline_test_novel_score.json` (n=205) — next_step F1 **0.336**, disposition F1 **0.286** (same weak pattern as iid).

---

## Nice-to-have dig: sentiment + C2 (fine-tuned `test_iid`)

- Sentiment accuracy **75%**; main confusions are **positive↔neutral** (20 + 15).  
- C2 invented share **6.0% (11/184)** — all **amount** inventions.  
- Detail: `reports/runB_sentiment_c2_dig.json`.

---

## How Run B was chosen (context)

1. LR sweep on seed 3407: `5e-5`, `1e-4`, `2e-4` (3 epochs each).  
2. Pick LR by val-64 average of outcome + next_step macro-F1 → **`2e-4`**.  
3. Retest best LR with seed **4242** → slightly better → **winner**.  
4. Save LoRA adapter + merge to bf16.

Sweep combo scores (outcome+next_step macro-F1 / 2):  
`5e-5` 0.898 · `1e-4` 0.965 · `2e-4` 0.966 · final seed 4242 **0.980**.

---

## Bottom line

| Question | Answer |
|---|---|
| Did fine-tuning work vs untuned? | **Yes**, strongly on next_step and disposition (iid + novel) |
| Is JSON formatting the problem? | **No** — both runs already at 100% valid JSON with thinking off |
| What GGUF to ship? | **Q8_0** (Q4 fails ≤1pt F1 rule on outcome) |
| Remaining soft spots? | Sentiment (~75% iid) and C2 invented amounts (~6%) |

---

## Source files

| Path | Role |
|---|---|
| `reports/run0_baseline_val64_score.json` | Untuned val-64 |
| `reports/run0_baseline_test_iid_score.json` | Untuned test_iid |
| `reports/run0_baseline_test_novel_score.json` | Untuned test_novel |
| `reports/runB_final_lr2e-4_seed4242_val64_score.json` | Fine-tuned val-64 |
| `reports/runB_winner.json` | Winner pointer |
| `reports/runB_sentiment_c2_dig.json` | Sentiment / C2 dig |
| `reports/runC_exports.json` | GGUF export paths |
| `reports/runC_q8_0_test_iid_score.json` | Q8_0 test_iid |
| `reports/runC_q4_k_m_test_iid_score.json` | Q4_K_M test_iid |
| `reports/runC_selection.json` | Ship pick |
| `reports/training_summary.md` | Full Run B table |
| `reports/GECX_FINAL_REVIEW_AND_TRAINING.md` | Dataset handoff |
