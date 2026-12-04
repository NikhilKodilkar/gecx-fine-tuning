# Phase 1 Gemini frontier runner (evaluation only).
# Requires GEMINI_API_KEY or GOOGLE_API_KEY in project-root .env
# Does NOT start any server. Does not use outputs for training.
#
# Examples:
#   .\scripts\run_gemini_frontier.ps1 -Smoke
#   .\scripts\run_gemini_frontier.ps1 -Split test_iid -Model gemini-3.5-flash-lite -Setting zero_shot
#   .\scripts\run_gemini_frontier.ps1 -Split test_novel -Model gemini-3.7-flash -Setting few_shot
#   .\scripts\run_gemini_frontier.ps1 -Split test_iid -Model gemini-3.5-flash-lite -Setting structured
#   .\scripts\run_gemini_frontier.ps1 -Split test_iid -Model gemini-3.7-flash -Thinking default

param(
    [switch]$Smoke,
    [string]$Split = "test_iid",
    [string]$Model = "gemini-3.5-flash-lite",
    [string]$Setting = "zero_shot",
    [string]$Thinking = "minimal",
    [int]$Limit = 0,
    [string]$SystemPrompt = ""
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

if ($Smoke) {
    python eval/frontier_gemini.py --smoke
    exit $LASTEXITCODE
}

$argsList = @(
    "eval/frontier_gemini.py",
    "--split", $Split,
    "--model", $Model,
    "--setting", $Setting,
    "--thinking", $Thinking
)
if ($Limit -gt 0) {
    $argsList += @("--limit", "$Limit")
}
if ($SystemPrompt -ne "") {
    $argsList += @("--system-prompt", $SystemPrompt)
}

python @argsList
exit $LASTEXITCODE
