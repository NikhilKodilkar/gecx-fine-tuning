#!/usr/bin/env bash
# Phase 1 Gemini baselines (flash + optional flagship). Reads keys from repo .env.
set -euo pipefail
cd /mnt/d/projects/gecx-optimizer
export PYTHONUNBUFFERED=1
# Prefer Windows python if WSL venv lacks deps; otherwise system/windows path via /mnt/c
PY="${PY:-python3}"
if command -v /mnt/c/Users/nikhi/AppData/Local/Programs/Python/Python313/python.exe >/dev/null 2>&1; then
  PY="/mnt/c/Users/nikhi/AppData/Local/Programs/Python/Python313/python.exe"
fi
LOGDIR=reports/pub/logs
mkdir -p "$LOGDIR"

echo "=== Gemini flash: all settings, both splits ==="
"$PY" -u scripts/phase1_gemini_eval.py \
  --models gemini-3.5-flash \
  --settings zero_shot,few_shot,structured \
  --splits test_iid,test_novel \
  --thinking-budget 0 \
  --max-output-tokens 2048 \
  --score \
  2>&1 | tee "$LOGDIR/phase1_gemini_flash.log"

echo "=== Gemini flagship attempt ==="
"$PY" -u scripts/phase1_gemini_eval.py \
  --models gemini-3.1-pro-preview \
  --settings zero_shot,few_shot,structured \
  --splits test_iid,test_novel \
  --thinking-budget 0 \
  --max-output-tokens 2048 \
  --score \
  2>&1 | tee "$LOGDIR/phase1_gemini_pro.log" || true

echo "=== phase1 gemini done ==="
