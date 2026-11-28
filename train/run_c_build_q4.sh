#!/usr/bin/env bash
# Build Q4_K_M from merged bf16 via F16 intermediate (do not requant from Q8).
set -euo pipefail
source "$HOME/venvs/gecx-qwen/bin/activate"
export HF_HOME="${HF_HOME:-$HOME/ai-model-cache}"
cd /mnt/d/projects/gecx-optimizer

RUNC="$HOME/gecx-training-checkpoints/runC"
MERGED="$HOME/gecx-training-checkpoints/runB/final_lr2e-4_seed4242/merged_bf16"
F16_DIR="$RUNC/gguf_f16"
F16="$F16_DIR/Qwen3.5-4B.F16.gguf"
Q4_DIR="$RUNC/gguf_q4_k_m_gguf"
Q4="$Q4_DIR/Qwen3.5-4B.Q4_K_M.gguf"
CONVERT="$HOME/.unsloth/llama.cpp/convert_hf_to_gguf.py"
QUANT="$HOME/.unsloth/llama.cpp/llama-quantize"

mkdir -p "$F16_DIR" "$Q4_DIR" "$RUNC/logs"

if [[ -f "$Q4" ]]; then
  q4_bytes=$(stat -c%s "$Q4" 2>/dev/null || echo 0)
  if [[ "$q4_bytes" -lt 1000000000 ]]; then
    echo "Removing undersized Q4 ($q4_bytes bytes): $Q4"
    rm -f "$Q4"
  fi
fi

if [[ ! -f "$F16" ]]; then
  echo "=== HF merged_bf16 -> F16 GGUF ==="
  python "$CONVERT" "$MERGED" --outfile "$F16" --outtype f16
fi
ls -lh "$F16"

if [[ ! -f "$Q4" ]]; then
  echo "=== Quantize F16 -> Q4_K_M ==="
  "$QUANT" "$F16" "$Q4" q4_K_M
fi

q4_bytes=$(stat -c%s "$Q4" 2>/dev/null || echo 0)
if [[ "$q4_bytes" -lt 1000000000 ]]; then
  echo "Q4 undersized after quantize ($q4_bytes bytes)" >&2
  exit 1
fi
ls -lh "$Q4"
echo "=== Q4 build done ==="
