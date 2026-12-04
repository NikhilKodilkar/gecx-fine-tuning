#!/usr/bin/env bash
# Kill Phase-3 score jobs that are NOT under the durable orchestrator.
set -euo pipefail
echo BEFORE
pgrep -af 'run_phase3_score|eval_greedy|run_phase234' || true

orch_pids="$(pgrep -f 'run_phase234_orchestrator.sh' || true)"
if [[ -z "$orch_pids" ]]; then
  echo "No orchestrator running; not killing anything."
  exit 0
fi
echo "ORCH_PIDS=$orch_pids"

is_under_orch() {
  local pid="$1"
  local pp="$pid"
  local i
  for i in 1 2 3 4 5 6 7 8 9 10; do
    pp="$(ps -o ppid= -p "$pp" 2>/dev/null | tr -d ' ')"
    if [[ -z "$pp" || "$pp" == "0" || "$pp" == "1" ]]; then
      return 1
    fi
    for op in $orch_pids; do
      if [[ "$pp" == "$op" ]]; then
        return 0
      fi
    done
    cmd="$(ps -o cmd= -p "$pp" 2>/dev/null || true)"
    if [[ "$cmd" == *run_phase234_orchestrator* ]]; then
      return 0
    fi
  done
  return 1
}

for pid in $(pgrep -f 'run_phase3_score_seeds.sh' || true); do
  if is_under_orch "$pid"; then
    echo "KEEP_SCORE $pid"
  else
    echo "KILL_DUP_SCORE $pid"
    pkill -P "$pid" 2>/dev/null || true
    kill "$pid" 2>/dev/null || true
  fi
done

# Also kill orphaned eval_greedy not under orch
for pid in $(pgrep -f 'eval_greedy_val.py' || true); do
  if is_under_orch "$pid"; then
    echo "KEEP_EVAL $pid"
  else
    echo "KILL_DUP_EVAL $pid"
    kill "$pid" 2>/dev/null || true
  fi
done

sleep 2
echo AFTER
pgrep -af 'run_phase3_score|eval_greedy|run_phase234' || echo NONE
nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv
