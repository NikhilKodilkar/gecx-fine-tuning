#!/usr/bin/env bash
# GECX Run A — MacBook MLX-LM pipeline test (NOT portable to Unsloth / 4090).
# Requires: latest mlx-lm with qwen3_5 support; bf16 MLX weights (no 4-bit for training).
#
# Example (run on Mac, from repo root):
#   bash train/train_mlx.sh
#
# Pass criteria (~100–200 steps): loss down, valid JSON ≥95% on 64 val examples,
# no non-empty <think>, adapter saves/reloads.

set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

MODEL="${MODEL:-Qwen/Qwen3.5-4B}"
DATA="${DATA:-data/sft/train.jsonl}"
OUT="${OUT:-train/outputs/runA_mlx}"
ITERS="${ITERS:-150}"
MAX_SEQ="${MAX_SEQ:-2048}"

mkdir -p "$OUT"

echo "Converting / ensuring MLX bf16 weights for $MODEL ..."
# Prefer mlx_lm convert without quantize. Adjust flags to your mlx-lm version.
python -m mlx_lm convert \
  --hf-path "$MODEL" \
  --mlx-path "$OUT/mlx_model" \
  -q false || true

echo "Fine-tuning with mlx_lm.lora (mask-prompt = assistant-only loss) ..."
python -m mlx_lm.lora \
  --model "$OUT/mlx_model" \
  --train \
  --data "$DATA" \
  --adapter-path "$OUT/adapter" \
  --batch-size 1 \
  --lora-layers 16 \
  --iters "$ITERS" \
  --max-seq-length "$MAX_SEQ" \
  --grad-checkpoint \
  --mask-prompt \
  --learning-rate 1e-4 \
  --steps-per-report 10 \
  --save-every 50

echo "Wrote adapter to $OUT/adapter"
echo "Next: run evaluation with frozen train/chat_template.jinja and enable_thinking=false"
