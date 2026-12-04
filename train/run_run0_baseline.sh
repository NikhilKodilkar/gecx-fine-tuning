#!/usr/bin/env bash
set -euo pipefail
source "$HOME/venvs/gecx-qwen/bin/activate"
export HF_HOME="${HF_HOME:-$HOME/ai-model-cache}"
cd /mnt/d/projects/gecx-optimizer
mkdir -p "$HOME/gecx-training-checkpoints/run0"

echo "=== Run 0: val64 ==="
python train/eval_greedy_val.py \
  --no-adapter \
  --val data/sft/val.jsonl \
  --n 64 \
  --pred-out reports/run0_baseline_val64_preds.jsonl \
  --score-out reports/run0_baseline_val64_score.json \
  --summary-out reports/run0_baseline_val64_summary.json \
  2>&1 | tee "$HOME/gecx-training-checkpoints/run0/val64.log"

echo "=== Run 0: test_iid full ==="
python train/eval_greedy_val.py \
  --no-adapter \
  --val data/sft/test_iid.jsonl \
  --n 0 \
  --pred-out reports/run0_baseline_test_iid_preds.jsonl \
  --score-out reports/run0_baseline_test_iid_score.json \
  --summary-out reports/run0_baseline_test_iid_summary.json \
  2>&1 | tee "$HOME/gecx-training-checkpoints/run0/test_iid.log"

echo "=== Run 0 done ==="
cat reports/run0_baseline_val64_summary.json
echo
cat reports/run0_baseline_test_iid_summary.json
