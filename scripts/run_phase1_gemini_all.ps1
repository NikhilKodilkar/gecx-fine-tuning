# Phase 1 Gemini: zero_shot → few_shot → structured, both models × both splits.
# Then zero_shot thinking=default for both models × both splits.
# Caching makes restarts free. Logs to reports/pub/phase1_gemini_run.log
# Does NOT start servers. Evaluation only.

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

$Log = Join-Path $Root "reports\pub\phase1_gemini_run.log"
$Models = @("gemini-3.5-flash-lite", "gemini-3.7-flash")
$Splits = @("test_iid", "test_novel")
$Settings = @("zero_shot", "few_shot", "structured")

function Write-Log([string]$msg) {
    $line = "[{0}] {1}" -f (Get-Date -Format "yyyy-MM-dd HH:mm:ss"), $msg
    Add-Content -Path $Log -Value $line
    Write-Host $line
}

function Run-One([string]$Model, [string]$Split, [string]$Setting, [string]$Thinking) {
    Write-Log "START model=$Model split=$Split setting=$Setting thinking=$Thinking"
    $env:PYTHONUNBUFFERED = "1"
    & python -u eval/frontier_gemini.py --split $Split --model $Model --setting $Setting --thinking $Thinking
    $code = $LASTEXITCODE
    Write-Log "END model=$Model split=$Split setting=$Setting thinking=$Thinking exit=$code"
    if ($code -ne 0) {
        Write-Log "WARN non-zero exit; continuing (cache preserves progress)"
    }
}

Write-Log "=== Phase 1 Gemini batch start ==="

foreach ($setting in $Settings) {
    foreach ($model in $Models) {
        foreach ($split in $Splits) {
            Run-One -Model $model -Split $split -Setting $setting -Thinking "minimal"
        }
    }
}

Write-Log "=== thinking=default zero_shot (both models × splits) ==="
foreach ($model in $Models) {
    foreach ($split in $Splits) {
        Run-One -Model $model -Split $split -Setting "zero_shot" -Thinking "default"
    }
}

Write-Log "=== Scoring + frontier.md ==="
& python scripts/write_frontier_md.py
Write-Log "write_frontier_md exit=$LASTEXITCODE"

Write-Log "=== Phase 1 Gemini batch complete ==="
exit 0
