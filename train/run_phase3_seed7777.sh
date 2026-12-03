#!/usr/bin/env bash
# Phase 3: train winner config with seed 7777, then merge bf16.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
source "$HOME/venvs/gecx-qwen/bin/activate"
export HF_HOME="${HF_HOME:-$HOME/ai-model-cache}"

CKPT="$HOME/gecx-training-checkpoints/runB"
NAME="final_lr2e-4_seed7777"
LOGDIR="$CKPT/logs"
mkdir -p "$LOGDIR" "$CKPT"

if [[ -f "$CKPT/$NAME/adapter/adapter_config.json" ]]; then
  echo "SKIP train $NAME (adapter exists)"
else
  echo "=== train $NAME ==="
  python train/run_b_train.py \
    --run-name "$NAME" \
    --lr 2e-4 \
    --seed 7777 \
    --epochs 3 \
    2>&1 | tee "$LOGDIR/${NAME}.log"
fi

MERGE_DIR="$CKPT/$NAME/merged_bf16"
if [[ -d "$MERGE_DIR" && -f "$MERGE_DIR/config.json" ]]; then
  echo "SKIP merge (exists)"
else
  echo "=== merge $NAME ==="
  python train/merge_adapter.py \
    --adapter "$CKPT/$NAME/adapter" \
    --out "$MERGE_DIR" \
    2>&1 | tee "$LOGDIR/merge_${NAME}.log"
fi

# Also ensure seed3407 has a merged bf16 for scoring consistency
MERGE3407="$CKPT/final_lr2e-4_seed3407/merged_bf16"
if [[ -d "$MERGE3407" && -f "$MERGE3407/config.json" ]]; then
  echo "SKIP merge seed3407 (exists)"
else
  echo "=== merge seed3407 ==="
  python train/merge_adapter.py \
    --adapter "$CKPT/final_lr2e-4_seed3407/adapter" \
    --out "$MERGE3407" \
    2>&1 | tee "$LOGDIR/merge_final_lr2e-4_seed3407.log"
fi

echo "=== phase3 train+merge done ==="
