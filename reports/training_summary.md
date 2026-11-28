# GECX training summary (Run B)

**Date:** 2026-11-27  
**Model:** `unsloth/Qwen3.5-4B` bf16 LoRA (thinking off, DeltaNet+attn+MLP)  
**Data:** `data/sft` v4.2  
**Eval slice:** fixed first 64 `val` examples, greedy decode  

## Winner

| | |
|---|---|
| Run | `final_lr2e-4_seed4242` |
| LR | `2e-4` |
| Seed | `4242` |
| Val-64 combo (0.5× outcome + next_step macro-F1) | **0.980** |
| Adapter | `~/gecx-training-checkpoints/runB/final_lr2e-4_seed4242/adapter` |
| Merged bf16 | `~/gecx-training-checkpoints/runB/final_lr2e-4_seed4242/merged_bf16` |

## Val-64 field scores

| Run | intent F1 | outcome F1 | next_step F1 | sentiment F1 | disposition F1 | invalid JSON | C2 invented |
|---|---|---|---|---|---|---|---|
| **Run 0 untuned baseline** | **0.517** | **0.840** | **0.405** | **0.737** | **0.193** | **0** | see score JSON |
| first-test (150 steps) | 1.00 | 0.983 | 0.877 | 0.757 | 0.985 | 0 | 6.25% |
| sweep lr=5e-5 seed=3407 | 1.00 | 0.827 | 0.969 | 0.756 | 0.922 | 0 | 6.25% |
| sweep lr=1e-4 seed=3407 | 1.00 | 0.990 | 0.940 | 0.789 | 0.986 | 0 | 6.25% |
| sweep lr=2e-4 seed=3407 | 1.00 | 0.973 | 0.960 | 0.770 | 0.971 | 0 | 6.25% |
| **final lr=2e-4 seed=4242** | **1.00** | **1.000** | **0.960** | **0.794** | **1.000** | **0** | **6.25%** |

## Run 0 vs Run B (val-64 accuracy)

| Field | Untuned | Fine-tuned winner |
|---|---|---|
| intent | 82.8% | 100% |
| outcome | 89.1% | 100% |
| next_step | 60.9% | 96.9% |
| sentiment | 73.4% | 78.1% |
| disposition | 42.2% | 100% |

Run 0 also scored full `test_iid` (n=184): intent 94.6% acc, next_step 60.3%, disposition 38.0% — reports in `reports/run0_baseline_*.json`.

Selection rule for LR/seed: maximize average of outcome + next_step macro-F1 on val-64.  
All scored runs: **0 think leaks**, **100% valid JSON**.

## Notes

- Fast path: `causal-conv1d` + FLA active in WSL.
- Peak VRAM during train ≈ 9.1 GB.
- Sentiment remains the weakest field; C2 amount invention on 4/64 is unchanged vs first-test.
- Next: Run 0 baseline (untuned) on same val-64 / `test_iid`, then Run C GGUF export check, then `test_novel`.

Details: `reports/runB_winner.json`, `reports/runB_sweep_selection.json`, `reports/runB_*_val64_score.json`.
