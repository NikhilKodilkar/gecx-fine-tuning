#!/usr/bin/env bash
# Phase 0.4: score final_lr2e-4_seed3407 on test_iid + test_novel (greedy).
set -euo pipefail
source "$HOME/venvs/gecx-qwen/bin/activate"
export HF_HOME="${HF_HOME:-$HOME/ai-model-cache}"
cd /mnt/d/projects/gecx-optimizer

ADAPTER="${ADAPTER:-$HOME/gecx-training-checkpoints/runB/final_lr2e-4_seed3407/adapter}"
LOGDIR="$HOME/gecx-training-checkpoints/runB/logs"
mkdir -p "$LOGDIR"

echo "=== seed3407 test_iid ==="
python train/eval_greedy_val.py \
  --adapter "$ADAPTER" \
  --val data/sft/test_iid.jsonl \
  --n 0 \
  --pred-out reports/runB_seed3407_test_iid_preds.jsonl \
  --score-out reports/runB_seed3407_test_iid_score.json \
  --summary-out reports/runB_seed3407_test_iid_summary.json \
  2>&1 | tee "$LOGDIR/seed3407_test_iid_eval.log"

echo "=== seed3407 test_novel ==="
python train/eval_greedy_val.py \
  --adapter "$ADAPTER" \
  --val data/sft/test_novel.jsonl \
  --n 0 \
  --pred-out reports/runB_seed3407_test_novel_preds.jsonl \
  --score-out reports/runB_seed3407_test_novel_score.json \
  --summary-out reports/runB_seed3407_test_novel_summary.json \
  2>&1 | tee "$LOGDIR/seed3407_test_novel_eval.log"

echo "=== done seed3407 ==="
