#!/usr/bin/env bash
# GECX Run B pipeline: LR sweep → pick best → 2 seeds → merge bf16.
# Run inside WSL:
#   source ~/venvs/gecx-qwen/bin/activate
#   export HF_HOME=$HOME/ai-model-cache
#   cd /mnt/d/projects/gecx-optimizer
#   bash train/run_b_pipeline.sh

set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
source "$HOME/venvs/gecx-qwen/bin/activate"
export HF_HOME="${HF_HOME:-$HOME/ai-model-cache}"

CKPT="$HOME/gecx-training-checkpoints/runB"
REPORTS="$ROOT/reports"
mkdir -p "$CKPT" "$REPORTS" "$CKPT/logs"

python train/verify_fast_path.py

score_run () {
  local name="$1"
  local adapter="$CKPT/$name/adapter"
  local pred="$REPORTS/runB_${name}_val64_preds.jsonl"
  local score="$REPORTS/runB_${name}_val64_score.json"
  local summary="$REPORTS/runB_${name}_val64_summary.json"
  echo "=== greedy val64 for $name ==="
  python train/eval_greedy_val.py \
    --adapter "$adapter" \
    --n 64 \
    --pred-out "$pred" \
    --score-out "$score" \
    --summary-out "$summary"
}

pick_score () {
  # prints: combo, outcome_f1, next_step_f1, name  (tab-separated)
  local score_json="$1"
  local name="$2"
  SCORE_JSON="$score_json" RUN_NAME="$name" python - <<'PY'
import json
import os
from pathlib import Path
p = Path(os.environ["SCORE_JSON"])
d = json.loads(p.read_text())
fields = d.get("fields", {})
outcome_f1 = float(fields.get("outcome", {}).get("macro_f1", 0))
next_f1 = float(fields.get("next_step", {}).get("macro_f1", 0))
combo = 0.5 * (outcome_f1 + next_f1)
print(f"{combo:.6f}\t{outcome_f1}\t{next_f1}\t{os.environ['RUN_NAME']}")
PY
}

echo "========== PHASE 1: LR sweep =========="
LRS=("5e-5" "1e-4" "2e-4")
SEED_SWEEP=3407
for lr in "${LRS[@]}"; do
  name="sweep_lr${lr}_seed${SEED_SWEEP}"
  # sanitize name (no dots issues): replace e- with e
  name="sweep_lr${lr}_seed${SEED_SWEEP}"
  name="${name//./p}"
  log="$CKPT/logs/${name}.log"
  if [[ -f "$CKPT/$name/adapter/adapter_config.json" ]]; then
    echo "SKIP train $name (adapter exists)"
  else
    echo "=== train $name ==="
    python train/run_b_train.py \
      --run-name "$name" \
      --lr "$lr" \
      --seed "$SEED_SWEEP" \
      --epochs 3 \
      2>&1 | tee "$log"
  fi
  if [[ ! -f "$REPORTS/runB_${name}_val64_score.json" ]]; then
    score_run "$name"
  else
    echo "SKIP score $name (score exists)"
  fi
done

echo "========== PHASE 1b: pick best LR =========="
BEST_LINE=""
BEST_COMBO="-1"
BEST_NAME=""
BEST_LR=""
for lr in "${LRS[@]}"; do
  name="sweep_lr${lr}_seed${SEED_SWEEP}"
  name="${name//./p}"
  line="$(pick_score "$REPORTS/runB_${name}_val64_score.json" "$name")"
  echo "score: $line"
  combo="$(echo "$line" | cut -f1)"
  # bash float compare via python
  better="$(python -c "print(1 if float('$combo')>float('$BEST_COMBO') else 0)")"
  if [[ "$better" == "1" ]]; then
    BEST_COMBO="$combo"
    BEST_LINE="$line"
    BEST_NAME="$name"
    BEST_LR="$lr"
  fi
done
echo "BEST_LR=$BEST_LR BEST_NAME=$BEST_NAME combo=$BEST_COMBO"
echo "$BEST_LINE" > "$REPORTS/runB_sweep_best.txt"
BEST_LR="$BEST_LR" BEST_NAME="$BEST_NAME" BEST_COMBO="$BEST_COMBO" SEED_SWEEP="$SEED_SWEEP" REPORTS="$REPORTS" python - <<'PY'
import json
import os
from pathlib import Path
Path(os.environ["REPORTS"], "runB_sweep_selection.json").write_text(json.dumps({
  "best_lr": os.environ["BEST_LR"],
  "best_run": os.environ["BEST_NAME"],
  "combo_outcome_nextstep_macro_f1": float(os.environ["BEST_COMBO"]),
  "seed_sweep": int(os.environ["SEED_SWEEP"]),
}, indent=2))
print("wrote runB_sweep_selection.json")
PY

echo "========== PHASE 2: best LR × 2 seeds =========="
SEEDS=(3407 4242)
# If best LR seed 3407 already trained in sweep, reuse; still ensure 4242 runs
for seed in "${SEEDS[@]}"; do
  name="final_lr${BEST_LR}_seed${seed}"
  name="${name//./p}"
  log="$CKPT/logs/${name}.log"
  # Reuse sweep adapter for seed 3407 if same LR
  if [[ "$seed" == "$SEED_SWEEP" && -f "$CKPT/$BEST_NAME/adapter/adapter_config.json" ]]; then
    echo "Reuse sweep run $BEST_NAME for seed $seed"
    mkdir -p "$CKPT/$name"
    if [[ ! -e "$CKPT/$name/adapter" ]]; then
      cp -a "$CKPT/$BEST_NAME/adapter" "$CKPT/$name/adapter"
      cp -f "$CKPT/$BEST_NAME/run_config.json" "$CKPT/$name/run_config.json" || true
    fi
    # Reuse score file if present
    if [[ -f "$REPORTS/runB_${BEST_NAME}_val64_score.json" && ! -f "$REPORTS/runB_${name}_val64_score.json" ]]; then
      cp -f "$REPORTS/runB_${BEST_NAME}_val64_score.json" "$REPORTS/runB_${name}_val64_score.json"
      cp -f "$REPORTS/runB_${BEST_NAME}_val64_summary.json" "$REPORTS/runB_${name}_val64_summary.json" || true
      cp -f "$REPORTS/runB_${BEST_NAME}_val64_preds.jsonl" "$REPORTS/runB_${name}_val64_preds.jsonl" || true
    fi
  elif [[ -f "$CKPT/$name/adapter/adapter_config.json" ]]; then
    echo "SKIP train $name (adapter exists)"
  else
    echo "=== train $name ==="
    python train/run_b_train.py \
      --run-name "$name" \
      --lr "$BEST_LR" \
      --seed "$seed" \
      --epochs 3 \
      2>&1 | tee "$log"
  fi
  if [[ ! -f "$REPORTS/runB_${name}_val64_score.json" ]]; then
    score_run "$name"
  fi
done

echo "========== PHASE 2b: pick best seed =========="
WIN_COMBO="-1"
WIN_NAME=""
for seed in "${SEEDS[@]}"; do
  name="final_lr${BEST_LR}_seed${seed}"
  name="${name//./p}"
  line="$(pick_score "$REPORTS/runB_${name}_val64_score.json" "$name")"
  echo "final score: $line"
  combo="$(echo "$line" | cut -f1)"
  better="$(python -c "print(1 if float('$combo')>float('$WIN_COMBO') else 0)")"
  if [[ "$better" == "1" ]]; then
    WIN_COMBO="$combo"
    WIN_NAME="$name"
  fi
done
echo "WINNER=$WIN_NAME combo=$WIN_COMBO"
WIN_NAME="$WIN_NAME" BEST_LR="$BEST_LR" WIN_COMBO="$WIN_COMBO" CKPT="$CKPT" REPORTS="$REPORTS" python - <<'PY'
import json
import os
from pathlib import Path
Path(os.environ["REPORTS"], "runB_winner.json").write_text(json.dumps({
  "winner_run": os.environ["WIN_NAME"],
  "best_lr": os.environ["BEST_LR"],
  "combo_outcome_nextstep_macro_f1": float(os.environ["WIN_COMBO"]),
  "adapter": str(Path(os.environ["CKPT"]) / os.environ["WIN_NAME"] / "adapter"),
}, indent=2))
print("wrote runB_winner.json")
PY

echo "========== PHASE 3: merge bf16 =========="
MERGE_DIR="$CKPT/$WIN_NAME/merged_bf16"
if [[ -d "$MERGE_DIR" && -f "$MERGE_DIR/config.json" ]]; then
  echo "SKIP merge (exists)"
else
  python train/merge_adapter.py \
    --adapter "$CKPT/$WIN_NAME/adapter" \
    --out "$MERGE_DIR" \
    2>&1 | tee "$CKPT/logs/merge_${WIN_NAME}.log"
fi

echo "========== Run B pipeline complete =========="
cat "$REPORTS/runB_winner.json"
