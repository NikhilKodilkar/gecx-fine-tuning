#!/usr/bin/env bash
set -euo pipefail
source "$HOME/venvs/gecx-qwen/bin/activate"
python - <<'PY'
import importlib.util
print("llama_cpp", bool(importlib.util.find_spec("llama_cpp")))
print("unsloth", bool(importlib.util.find_spec("unsloth")))
PY
echo "--- winner ---"
ls -la "$HOME/gecx-training-checkpoints/runB/final_lr2e-4_seed4242"
echo "--- merged ---"
ls "$HOME/gecx-training-checkpoints/runB/final_lr2e-4_seed4242/merged_bf16" | head
command -v llama-cli || true
command -v llama-gguf || true
