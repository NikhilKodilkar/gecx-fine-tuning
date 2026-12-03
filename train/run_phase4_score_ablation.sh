#!/usr/bin/env bash
# Phase 4: score v1 adapters on v4.2 test labels (shared fields).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
source "$HOME/venvs/gecx-qwen/bin/activate"
export HF_HOME="${HF_HOME:-$HOME/ai-model-cache}"

CKPT="$HOME/gecx-training-checkpoints/runAblationV1"
LOGDIR="$CKPT/logs"
mkdir -p "$LOGDIR" reports/pub/preds reports/pub/scores

for seed in 3407 4242 7777; do
  adapter="$CKPT/v1_lr2e-4_seed${seed}/adapter"
  for split in test_iid test_novel; do
    pred="reports/pub/preds/ablation_v1_seed${seed}_${split}_preds.jsonl"
    score="reports/pub/scores/ablation_v1_seed${seed}_${split}_score.json"
    summary="reports/pub/ablation_v1_seed${seed}_${split}_summary.json"
    if [[ -f "$score" ]]; then
      echo "SKIP $seed $split"
      continue
    fi
    echo "=== score v1 seed$seed $split ==="
    python train/eval_greedy_val.py \
      --adapter "$adapter" \
      --val "data/sft/${split}.jsonl" \
      --n 0 \
      --pred-out "$pred" \
      --score-out "$score" \
      --summary-out "$summary" \
      2>&1 | tee "$LOGDIR/score_v1_seed${seed}_${split}.log"
  done
done

echo "=== phase4 scoring done ==="
