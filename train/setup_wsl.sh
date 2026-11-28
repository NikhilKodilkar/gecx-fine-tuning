#!/usr/bin/env bash
# GECX Run B env inside WSL2 Ubuntu (required for causal-conv1d / fast GDN path).
# Native Windows cannot build causal-conv1d; check_env.py will FAIL there by design.
#
# From PowerShell:
#   wsl -d Ubuntu
#   cd /mnt/d/projects/gecx-optimizer
#   bash train/setup_wsl.sh

set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

if ! command -v python3.12 >/dev/null 2>&1; then
  echo "Installing Python 3.12..."
  sudo apt-get update
  sudo apt-get install -y python3.12 python3.12-venv python3.12-dev build-essential
fi

VENV="$ROOT/train/.venv-wsl"
if [[ ! -d "$VENV" ]]; then
  python3.12 -m venv "$VENV"
fi
# shellcheck disable=SC1091
source "$VENV/bin/activate"
pip install -U pip wheel setuptools

echo "Installing CUDA torch (adjust cu index to match your WSL driver)..."
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu128

echo "Installing Unsloth..."
pip install -U unsloth unsloth_zoo

echo "Reassert CUDA torch after unsloth..."
pip install --force-reinstall --no-deps torch torchvision --index-url https://download.pytorch.org/whl/cu128

echo "Installing FLA + causal-conv1d..."
pip install --no-build-isolation "flash-linear-attention>=0.4.2"
pip install --no-build-isolation causal-conv1d

pip install datasets accelerate peft trl "transformers>=5.0.0" sentencepiece protobuf huggingface_hub safetensors bitsandbytes numpy tqdm pyyaml

python - <<'PY'
import torch
print("torch", torch.__version__, "cuda", torch.cuda.is_available())
assert torch.cuda.is_available(), "CUDA not visible inside WSL — install NVIDIA WSL driver"
PY

python train/check_env.py
python train/freeze_template.py --measure-all
echo "Next: python train/check_lora.py && python train/train_unsloth.py --smoke"
