# First GECX test train on 4090 via WSL2 (150 steps by default).
# Usage:
#   powershell -ExecutionPolicy Bypass -File train\run_first_test.ps1
#   powershell -ExecutionPolicy Bypass -File train\run_first_test.ps1 -MaxSteps 100

param(
  [int]$MaxSteps = 150
)

$ErrorActionPreference = "Stop"

$bash = @"
set -euo pipefail
source `$HOME/venvs/gecx-qwen/bin/activate
export HF_HOME=`$HOME/ai-model-cache
cd /mnt/d/projects/gecx-optimizer
mkdir -p `$HOME/gecx-training-checkpoints
echo '=== verify fast path ==='
python train/verify_fast_path.py
echo '=== first test train (max_steps=$MaxSteps) ==='
python train/first_test_train.py --max-steps $MaxSteps 2>&1 | tee `$HOME/gecx-training-checkpoints/first-test.log
echo '=== done ==='
tail -n 30 `$HOME/gecx-training-checkpoints/first-test.log
"@

wsl.exe -d Ubuntu -- bash -lc $bash
if ($LASTEXITCODE -ne 0) { throw "first test train failed (exit $LASTEXITCODE)" }
