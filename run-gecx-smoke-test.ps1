# GECX Qwen3.5-4B LoRA smoke test
# Run from Windows PowerShell (any working directory):
#   powershell -ExecutionPolicy Bypass -File "D:\projects\gecx-qwen-setup\run-gecx-smoke-test.ps1"

$ErrorActionPreference = 'Stop'

$ubuntuScript = @'
set -euo pipefail
cd /mnt/d/projects/gecx-qwen-setup
source "$HOME/venvs/gecx-qwen/bin/activate"
export HF_HOME="$HOME/ai-model-cache"
mkdir -p "$HOME/gecx-training-checkpoints" "$HF_HOME"

if ! command -v nvidia-smi >/dev/null 2>&1; then
  echo "ERROR: nvidia-smi not found in Ubuntu." >&2
  exit 1
fi
nvidia-smi

if [ ! -f scripts/training/smoke_test.py ]; then
  echo "ERROR: scripts/training/smoke_test.py not found." >&2
  exit 1
fi

log="$HOME/gecx-training-checkpoints/smoke-test.log"
echo "Running LoRA smoke test; log: $log"
python scripts/training/smoke_test.py 2>&1 | tee "$log"
echo
 echo "===== Last 40 log lines ====="
tail -n 40 "$log"
'@

& wsl.exe -d Ubuntu -- bash -lc $ubuntuScript
if ($LASTEXITCODE -ne 0) { throw "GECX smoke test failed (exit code $LASTEXITCODE)." }
