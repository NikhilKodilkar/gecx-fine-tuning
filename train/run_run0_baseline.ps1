# Run 0: untuned Qwen3.5-4B baseline
$ErrorActionPreference = "Stop"
wsl.exe -d Ubuntu -- bash -lc "chmod +x /mnt/d/projects/gecx-optimizer/train/run_run0_baseline.sh; bash /mnt/d/projects/gecx-optimizer/train/run_run0_baseline.sh"
if ($LASTEXITCODE -ne 0) { throw "Run 0 baseline failed (exit $LASTEXITCODE)" }
