#!/usr/bin/env bash
# Score Run B winner on test_iid + test_novel (greedy, thinking off).
set -euo pipefail
source "$HOME/venvs/gecx-qwen/bin/activate"
export HF_HOME="${HF_HOME:-$HOME/ai-model-cache}"
cd /mnt/d/projects/gecx-optimizer

ADAPTER="${ADAPTER:-$HOME/gecx-training-checkpoints/runB/final_lr2e-4_seed4242/adapter}"
mkdir -p "$HOME/gecx-training-checkpoints/runB/logs"

echo "=== Run B winner: test_iid ==="
python train/eval_greedy_val.py \
  --adapter "$ADAPTER" \
  --val data/sft/test_iid.jsonl \
  --n 0 \
  --pred-out reports/runB_winner_test_iid_preds.jsonl \
  --score-out reports/runB_winner_test_iid_score.json \
  --summary-out reports/runB_winner_test_iid_summary.json \
  2>&1 | tee "$HOME/gecx-training-checkpoints/runB/logs/test_iid_eval.log"

echo "=== Run B winner: test_novel ==="
python train/eval_greedy_val.py \
  --adapter "$ADAPTER" \
  --val data/sft/test_novel.jsonl \
  --n 0 \
  --pred-out reports/runB_winner_test_novel_preds.jsonl \
  --score-out reports/runB_winner_test_novel_score.json \
  --summary-out reports/runB_winner_test_novel_summary.json \
  2>&1 | tee "$HOME/gecx-training-checkpoints/runB/logs/test_novel_eval.log"

echo "=== done ==="
cat reports/runB_winner_test_iid_summary.json
echo
cat reports/runB_winner_test_novel_summary.json
