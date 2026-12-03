#!/usr/bin/env bash
# Phase 4: train v1-label ablation with winner config × seeds 3407,4242,7777.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
source "$HOME/venvs/gecx-qwen/bin/activate"
export HF_HOME="${HF_HOME:-$HOME/ai-model-cache}"

CKPT="$HOME/gecx-training-checkpoints/runAblationV1"
LOGDIR="$CKPT/logs"
mkdir -p "$LOGDIR"

TRAIN="$ROOT/data/sft_v1/train.jsonl"
VAL="$ROOT/data/sft_v1/val.jsonl"
if [[ ! -f "$TRAIN" ]]; then
  echo "Building sft_v1..."
  python scripts/build_sft_v1.py
fi

for seed in 3407 4242 7777; do
  name="v1_lr2e-4_seed${seed}"
  if [[ -f "$CKPT/$name/adapter/adapter_config.json" ]]; then
    echo "SKIP train $name"
  else
    echo "=== train $name ==="
    python train/run_b_train.py \
      --run-name "$name" \
      --ckpt-root "$CKPT" \
      --train "$TRAIN" \
      --val "$VAL" \
      --lr 2e-4 \
      --seed "$seed" \
      --epochs 3 \
      2>&1 | tee "$LOGDIR/${name}.log"
  fi
done

echo "=== phase4 v1 trains done ==="
