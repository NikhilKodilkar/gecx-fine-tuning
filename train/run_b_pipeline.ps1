# Launch Run B full pipeline in WSL (LR sweep → 2 seeds → merge).
# Expect ~1.5–3 hours. Log: ~/gecx-training-checkpoints/runB/logs/pipeline.log
$ErrorActionPreference = "Stop"
$bash = @'
set -euo pipefail
source $HOME/venvs/gecx-qwen/bin/activate
export HF_HOME=$HOME/ai-model-cache
cd /mnt/d/projects/gecx-optimizer
mkdir -p $HOME/gecx-training-checkpoints/runB/logs
bash train/run_b_pipeline.sh 2>&1 | tee $HOME/gecx-training-checkpoints/runB/logs/pipeline.log
'@
wsl.exe -d Ubuntu -- bash -lc $bash
if ($LASTEXITCODE -ne 0) { throw "Run B pipeline failed (exit $LASTEXITCODE)" }
