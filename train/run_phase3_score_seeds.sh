#!/usr/bin/env bash
# Phase 3: score seeds 3407, 4242, 7777 on test_iid + test_novel (via adapters).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
source "$HOME/venvs/gecx-qwen/bin/activate"
export HF_HOME="${HF_HOME:-$HOME/ai-model-cache}"

CKPT="$HOME/gecx-training-checkpoints/runB"
LOGDIR="$CKPT/logs"
mkdir -p "$LOGDIR" reports/pub/scores reports/pub/preds

score_seed () {
  local seed="$1"
  local adapter="$CKPT/final_lr2e-4_seed${seed}/adapter"
  local tag="seed${seed}"
  for split in test_iid test_novel; do
    local pred="reports/pub/preds/runB_${tag}_${split}_preds.jsonl"
    local score="reports/pub/scores/runB_${tag}_${split}_score.json"
    local summary="reports/pub/${tag}_${split}_summary.json"
    # Reuse existing phase0 artifacts for 3407/4242 when present under reports/
    if [[ "$seed" == "3407" && -f "reports/runB_seed3407_${split}_score.json" && ! -f "$score" ]]; then
      cp -f "reports/runB_seed3407_${split}_preds.jsonl" "$pred" || true
      cp -f "reports/runB_seed3407_${split}_score.json" "$score"
      cp -f "reports/runB_seed3407_${split}_summary.json" "$summary" || true
      echo "REUSED phase0 $tag $split"
      continue
    fi
    if [[ "$seed" == "4242" && -f "reports/runB_winner_${split}_score.json" && ! -f "$score" ]]; then
      cp -f "reports/runB_winner_${split}_preds.jsonl" "$pred" || true
      cp -f "reports/runB_winner_${split}_score.json" "$score"
      cp -f "reports/runB_winner_${split}_summary.json" "$summary" || true
      echo "REUSED winner $tag $split"
      continue
    fi
    if [[ -f "$score" ]]; then
      echo "SKIP score $tag $split (exists)"
      continue
    fi
    echo "=== score $tag $split ==="
    python train/eval_greedy_val.py \
      --adapter "$adapter" \
      --val "data/sft/${split}.jsonl" \
      --n 0 \
      --pred-out "$pred" \
      --score-out "$score" \
      --summary-out "$summary" \
      2>&1 | tee "$LOGDIR/${tag}_${split}_eval.log"
  done
}

for seed in 3407 4242 7777; do
  score_seed "$seed"
done

echo "=== phase3 scoring done ==="
