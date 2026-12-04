#!/usr/bin/env bash
# After Q8+Q4 exist: write exports, score test_iid, select, nice-to-haves.
set -euo pipefail
source "$HOME/venvs/gecx-qwen/bin/activate"
export HF_HOME="${HF_HOME:-$HOME/ai-model-cache}"
# Prefer uv-local bin if present
export PATH="$HOME/.local/bin:$PATH"
cd /mnt/d/projects/gecx-optimizer

RUNC="$HOME/gecx-training-checkpoints/runC"
Q8="$RUNC/gguf_q8_0_gguf/Qwen3.5-4B.Q8_0.gguf"
Q4="$RUNC/gguf_q4_k_m_gguf/Qwen3.5-4B.Q4_K_M.gguf"
mkdir -p "$RUNC/logs"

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

echo "=== remaining bundle done ==="
cat reports/runC_selection.json
