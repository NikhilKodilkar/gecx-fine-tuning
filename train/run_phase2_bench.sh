#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
source "$HOME/venvs/gecx-qwen/bin/activate"
export HF_HOME="${HF_HOME:-$HOME/ai-model-cache}"
export PYTHONUNBUFFERED=1

LOGDIR="$HOME/gecx-training-checkpoints/runB/logs"
mkdir -p "$LOGDIR"
GGUF="$HOME/gecx-training-checkpoints/runC/gguf_q8_0_gguf/Qwen3.5-4B.Q8_0.gguf"

echo "=== phase2 bench start $(date -Is) ==="
python -c "import llama_cpp; print('llama_cpp', llama_cpp.__file__)"
ls -lh "$GGUF"
python -u scripts/bench_q8_llamacpp.py --gguf "$GGUF" --runs 3
echo "=== regenerating cost_latency.md ==="
python -u scripts/write_cost_latency_md.py
echo "=== phase2 bench done $(date -Is) ==="
