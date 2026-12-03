#!/usr/bin/env bash
# Phase 2: Q8_0 latency/throughput bench + rewrite cost_latency.md / fig1.
# Requires CUDA-enabled llama-cpp-python (supports_gpu_offload=True).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
source "$HOME/venvs/gecx-qwen/bin/activate"
export HF_HOME="${HF_HOME:-$HOME/ai-model-cache}"
export PYTHONUNBUFFERED=1
VENV_SITE="$HOME/venvs/gecx-qwen/lib/python3.12/site-packages"
export LD_LIBRARY_PATH="$VENV_SITE/nvidia/cu13/lib:$VENV_SITE/nvidia/cudnn/lib:/usr/lib/wsl/lib:${LD_LIBRARY_PATH:-}"

LOGDIR="$HOME/gecx-training-checkpoints/logs"
mkdir -p "$LOGDIR" reports/pub

python - <<'PY'
from llama_cpp import llama_cpp as C
ok = bool(C.llama_supports_gpu_offload())
print("supports_gpu_offload", ok)
if not ok:
    raise SystemExit("FATAL: llama-cpp-python has no GPU offload; refuse CPU bench")
PY

BENCH_OUT="reports/pub/bench_q8_llamacpp.json"
echo "=== Phase 2 Q8 bench ==="
python scripts/bench_q8_llamacpp.py \
  --gguf "$HOME/gecx-training-checkpoints/runC/gguf_q8_0_gguf/Qwen3.5-4B.Q8_0.gguf" \
  --out "$BENCH_OUT" \
  2>&1 | tee -a "$LOGDIR/bench_q8_llamacpp.log"

echo "=== rewrite cost_latency.md ==="
python scripts/write_cost_latency_md.py

echo "=== Phase 2 DONE ==="
echo DONE > "$LOGDIR/phase2_q8_bench.done"
