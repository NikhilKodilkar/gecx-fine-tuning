#!/usr/bin/env bash
# Durable Phase 2–4 orchestrator. One GPU owner at a time.
# Launch via: nohup bash train/run_phase234_orchestrator.sh >> LOG 2>&1 &
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
source "$HOME/venvs/gecx-qwen/bin/activate"
export HF_HOME="${HF_HOME:-$HOME/ai-model-cache}"
export PYTHONUNBUFFERED=1
# llama-cpp-python CUDA wheel needs torch's NVIDIA runtime libs on LD_LIBRARY_PATH
VENV_SITE="$HOME/venvs/gecx-qwen/lib/python3.12/site-packages"
export LD_LIBRARY_PATH="$VENV_SITE/nvidia/cu13/lib:$VENV_SITE/nvidia/cudnn/lib:/usr/lib/wsl/lib:${LD_LIBRARY_PATH:-}"

LOGDIR="$HOME/gecx-training-checkpoints/logs"
mkdir -p "$LOGDIR" reports/pub/scores reports/pub/preds reports/pub/logs
ORCH_LOG="$LOGDIR/phase234_orchestrator.log"
stamp() { date -Is; }
log() { echo "[$(stamp)] $*" | tee -a "$ORCH_LOG"; }

log "=== Phase 2–4 orchestrator START ==="
nvidia-smi --query-gpu=memory.used,utilization.gpu,power.draw --format=csv | tee -a "$ORCH_LOG"

# ---------- Phase 3: score seeds + seeds_ci.md ----------
log "=== Phase 3 scoring ==="
bash train/run_phase3_score_seeds.sh 2>&1 | tee -a "$LOGDIR/phase3_score_seeds.log"
log "=== write seeds_ci.md ==="
python scripts/write_seeds_ci_md.py 2>&1 | tee -a "$ORCH_LOG" || true

# ---------- Phase 2: Q8 latency/throughput bench ----------
BENCH_OUT="reports/pub/bench_q8_llamacpp.json"
if [[ -f "$BENCH_OUT" ]]; then
  log "SKIP Q8 bench (exists: $BENCH_OUT)"
else
  log "=== Phase 2 Q8 bench (llama-cpp-python) ==="
  python scripts/bench_q8_llamacpp.py \
    --gguf "$HOME/gecx-training-checkpoints/runC/gguf_q8_0_gguf/Qwen3.5-4B.Q8_0.gguf" \
    --out "$BENCH_OUT" \
    2>&1 | tee -a "$LOGDIR/bench_q8_llamacpp.log"
fi
log "=== rewrite cost_latency.md ==="
python scripts/write_cost_latency_md.py 2>&1 | tee -a "$ORCH_LOG"

# ---------- Phase 4: v1 ablation train → score → report ----------
log "=== Phase 4 ablation train ==="
bash train/run_phase4_ablation_v1.sh 2>&1 | tee -a "$LOGDIR/phase4_ablation_train.log"
log "=== Phase 4 ablation score ==="
bash train/run_phase4_score_ablation.sh 2>&1 | tee -a "$LOGDIR/phase4_ablation_score.log"
log "=== write ablation_v1_v4.md ==="
python scripts/write_ablation_v1_v4_md.py 2>&1 | tee -a "$ORCH_LOG" || true

log "=== Phase 2–4 orchestrator DONE ==="
nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv | tee -a "$ORCH_LOG"
echo DONE > "$LOGDIR/phase234_orchestrator.done"
