# Scaffold + first-test status (2026-11-27)

## First real test train (WSL, 150 steps) — PASSED

| Item | Result |
|---|---|
| Env | `~/venvs/gecx-qwen` + Astral `causal-conv1d==1.7.0+cu.13.2.torch.2.14` |
| Fast path | OK (no fallback warning) |
| Data | `data/sft/train.jsonl` (1,302) + frozen template, thinking OFF |
| LoRA | All 12 targets incl. DeltaNet; **32.5M** trainable (was 21M without DeltaNet) |
| Mask | Assistant JSON + empty `<think>` only |
| Steps | 150 @ ~2.2 s/step after warm-up (~7.5 min total) |
| Loss | train **0.305** · val **0.254** |
| VRAM | **9.1 GB** peak |
| Adapter | `~/gecx-training-checkpoints/first-test/adapter` |

Re-run: `powershell -ExecutionPolicy Bypass -File train\run_first_test.ps1`

## Your earlier 5-step smoke — notes

- Loss dropped (good), but **`causal_conv1d` was missing** → slow path.
- LoRA missed DeltaNet modules (`in_proj_*` / `out_proj`) → only 21M params.
- Toy synthetic rows, not GECX v4.2 SFT.

## Native Windows

Still cannot build `causal-conv1d`. Keep training in WSL. Windows `train/.venv` is for tokenizer/template freeze only.
