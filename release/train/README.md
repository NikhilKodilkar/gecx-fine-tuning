# GECX fine-tuning (Qwen3.5-4B)

**Run A** = Mac MLX pipeline test · **Run B** = this RTX 4090 (Unsloth, real model)

Spec: bf16 LoRA only (no QLoRA), thinking **off**, LoRA on full-attention + Gated DeltaNet + MLP, assistant-only loss, packing off, `max_seq_length=2048`.

## 4090 quick start (WSL2 — required)

Native Windows cannot build `causal-conv1d`, so `check_env.py` fails there by design. Use **WSL2 Ubuntu** (already on this machine):

```powershell
wsl -d Ubuntu
cd /mnt/d/projects/gecx-optimizer
bash train/setup_wsl.sh
source train/.venv-wsl/bin/activate
python train/check_env.py --load-model
python train/check_lora.py
python train/train_unsloth.py --smoke
```

Windows-only scaffolding (tokenizer / template freeze) still works via `train\setup_venv.ps1` + `train\.venv`. See `STATUS.md`.

Abort if `check_env.py` says the fast linear-attention path is off.

## Deliverables in this folder

| File | Role |
|---|---|
| `requirements-cuda.txt` / `requirements-mlx.txt` | Install pins |
| `setup_venv.ps1` | Windows 3.12 venv + Unsloth + FLA |
| `check_env.py` | CUDA / transformers v5 / FLA gate |
| `check_lora.py` | Every language layer has adapter; no vision |
| `freeze_template.py` | Writes `chat_template.jinja` + `rendered_samples.txt` |
| `train_unsloth.py` | Run B trainer |
| `train_mlx.sh` | Run A stub (Mac) |
| `default_run_config.json` | Hyperparameters |

## Notes

- Model: `Qwen/Qwen3.5-4B` (post-trained chat). Record revision in `run_config.json`.
- Merge adapter into base weights before vLLM serving (dynamic LoRA may miss DeltaNet modules).
- vLLM 0.16.0 does **not** support Qwen3.5 — use a newer build when serving.
- First training steps are slow (Triton / compile warm-up). Don’t kill the run early.
