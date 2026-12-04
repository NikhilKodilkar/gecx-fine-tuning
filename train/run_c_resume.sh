#!/usr/bin/env bash
# Resume Run C: keep existing Q8; build Q4 from merged bf16 → F16 → q4_k_m; score; nice-to-haves.
set -euo pipefail
source "$HOME/venvs/gecx-qwen/bin/activate"
export HF_HOME="${HF_HOME:-$HOME/ai-model-cache}"
cd /mnt/d/projects/gecx-optimizer

RUNC="$HOME/gecx-training-checkpoints/runC"
MERGED="$HOME/gecx-training-checkpoints/runB/final_lr2e-4_seed4242/merged_bf16"
Q8="$RUNC/gguf_q8_0_gguf/Qwen3.5-4B.Q8_0.gguf"
F16_DIR="$RUNC/gguf_f16"
F16="$F16_DIR/Qwen3.5-4B.F16.gguf"
Q4_DIR="$RUNC/gguf_q4_k_m_gguf"
Q4="$Q4_DIR/Qwen3.5-4B.Q4_K_M.gguf"
CONVERT="$HOME/.unsloth/llama.cpp/convert_hf_to_gguf.py"
QUANT="$HOME/.unsloth/llama.cpp/llama-quantize"

mkdir -p "$F16_DIR" "$Q4_DIR" "$RUNC/logs"

if [[ ! -f "$Q8" ]]; then
  echo "Missing Q8 at $Q8 — re-run export first" >&2
  exit 1
fi

# Reject incomplete quant leftovers (< 1 GiB for a 4B Q4)
if [[ -f "$Q4" ]]; then
  q4_bytes=$(stat -c%s "$Q4" 2>/dev/null || echo 0)
  if [[ "$q4_bytes" -lt 1000000000 ]]; then
    echo "Removing undersized Q4 ($q4_bytes bytes): $Q4"
    rm -f "$Q4"
  fi
fi

if [[ ! -f "$Q4" ]]; then
  if [[ ! -f "$F16" ]]; then
    echo "=== HF merged_bf16 -> F16 GGUF ==="
    python "$CONVERT" "$MERGED" --outfile "$F16" --outtype f16
  fi
  echo "=== Quantize F16 -> Q4_K_M ==="
  "$QUANT" "$F16" "$Q4" q4_K_M
  q4_bytes=$(stat -c%s "$Q4" 2>/dev/null || echo 0)
  if [[ "$q4_bytes" -lt 1000000000 ]]; then
    echo "Q4 still undersized after quantize ($q4_bytes bytes)" >&2
    exit 1
  fi
fi

ls -lh "$Q8" "$Q4"

python - <<PY
import json
from pathlib import Path
from datetime import datetime, timezone
out = {
  "started_at": datetime.now(timezone.utc).isoformat(),
  "adapter": str(Path.home()/"gecx-training-checkpoints"/"runB"/"final_lr2e-4_seed4242"/"adapter"),
  "note": "q8 from Unsloth; q4 via convert_hf_to_gguf(F16) + llama-quantize from merged_bf16",
  "exports": [
    {"method": "q8_0", "dir": str(Path("$Q8").parent), "gguf_files": ["$Q8"], "ok": True},
    {"method": "q4_k_m", "dir": str(Path("$Q4").parent), "gguf_files": ["$Q4"], "ok": True},
  ],
  "finished_at": datetime.now(timezone.utc).isoformat(),
}
Path("reports/runC_exports.json").write_text(json.dumps(out, indent=2))
print("wrote reports/runC_exports.json")
PY

echo "=== score q8_0 test_iid ==="
python train/eval_gguf_test_iid.py \
  --gguf "$Q8" \
  --pred-out reports/runC_q8_0_test_iid_preds.jsonl \
  --score-out reports/runC_q8_0_test_iid_score.json \
  --summary-out reports/runC_q8_0_test_iid_summary.json \
  2>&1 | tee "$RUNC/logs/score_q8.log"

echo "=== score q4_k_m test_iid ==="
python train/eval_gguf_test_iid.py \
  --gguf "$Q4" \
  --pred-out reports/runC_q4_k_m_test_iid_preds.jsonl \
  --score-out reports/runC_q4_k_m_test_iid_score.json \
  --summary-out reports/runC_q4_k_m_test_iid_summary.json \
  2>&1 | tee "$RUNC/logs/score_q4.log"

python train/run_c_select.py | tee "$RUNC/logs/select.log"

echo "=== untuned test_novel ==="
python train/eval_greedy_val.py \
  --no-adapter \
  --val data/sft/test_novel.jsonl \
  --n 0 \
  --pred-out reports/run0_baseline_test_novel_preds.jsonl \
  --score-out reports/run0_baseline_test_novel_score.json \
  --summary-out reports/run0_baseline_test_novel_summary.json \
  2>&1 | tee "$HOME/gecx-training-checkpoints/run0/test_novel.log"

python train/analyze_sentiment_c2.py

echo "=== resume bundle done ==="
cat reports/runC_selection.json
