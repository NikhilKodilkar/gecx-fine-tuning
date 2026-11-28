# Greedy decode 64 val examples with first-test adapter (WSL).
param(
  [int]$N = 64
)

$ErrorActionPreference = "Stop"
$bash = @"
set -euo pipefail
source `$HOME/venvs/gecx-qwen/bin/activate
export HF_HOME=`$HOME/ai-model-cache
cd /mnt/d/projects/gecx-optimizer
python train/eval_greedy_val.py --n $N 2>&1 | tee `$HOME/gecx-training-checkpoints/first-test/val64_eval.log
echo '=== summary ==='
cat reports/first_test_val64_summary.json
"@
wsl.exe -d Ubuntu -- bash -lc $bash
if ($LASTEXITCODE -ne 0) { throw "val64 eval failed (exit $LASTEXITCODE)" }
