#!/usr/bin/env bash
# Detached Phase 2 Q8 bench launcher (writes PID file).
set -euo pipefail
LOGDIR="$HOME/gecx-training-checkpoints/logs"
mkdir -p "$LOGDIR"
ROOT="/mnt/d/projects/gecx-optimizer"
nohup bash "$ROOT/train/run_phase2_q8_bench.sh" >> "$LOGDIR/phase2_q8_bench.nohup" 2>&1 &
echo $! > "$LOGDIR/phase2_q8_bench.pid"
echo "LAUNCHED_PID=$(cat "$LOGDIR/phase2_q8_bench.pid")"
