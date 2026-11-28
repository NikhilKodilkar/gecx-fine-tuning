#!/usr/bin/env bash
# Run C + nice-to-haves (untuned test_novel, sentiment/C2 dig).
set -euo pipefail
source "$HOME/venvs/gecx-qwen/bin/activate"
export HF_HOME="${HF_HOME:-$HOME/ai-model-cache}"
cd /mnt/d/projects/gecx-optimizer
mkdir -p "$HOME/gecx-training-checkpoints/runC/logs" "$HOME/gecx-training-checkpoints/run0"

echo "===== 1) Run C pipeline ====="
bash train/run_c_pipeline.sh

echo "===== 2) Untuned baseline on test_novel ====="
python train/eval_greedy_val.py \
  --no-adapter \
  --val data/sft/test_novel.jsonl \
  --n 0 \
  --pred-out reports/run0_baseline_test_novel_preds.jsonl \
  --score-out reports/run0_baseline_test_novel_score.json \
  --summary-out reports/run0_baseline_test_novel_summary.json \
  2>&1 | tee "$HOME/gecx-training-checkpoints/run0/test_novel.log"

echo "===== 3) Sentiment / C2 dig ====="
python train/analyze_sentiment_c2.py

echo "===== remaining bundle done ====="
