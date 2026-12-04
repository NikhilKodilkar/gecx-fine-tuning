# Rerun Gemini Flash matrix on test_novel with system_prompt_d8fix.txt.
# Evaluation only. Does not mutate data/sft/system_prompt.txt.
# Cache keys: <setting>_d8fix under reports/pub/cache/<model>/test_novel/
# Sequential + frontier inter-call sleep for rate limits.

$ErrorActionPreference = "Continue"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

$Log = Join-Path $Root "reports\pub\gemini_d8fix_test_novel_run.log"
$Prompt = "data/sft/system_prompt_d8fix.txt"
$Models = @("gemini-3.5-flash-lite", "gemini-3.7-flash")
$Settings = @("zero_shot", "few_shot", "structured")
$Split = "test_novel"

function Write-Log([string]$msg) {
    $line = "[{0}] {1}" -f (Get-Date -Format "yyyy-MM-dd HH:mm:ss"), $msg
    Add-Content -Path $Log -Value $line
    Write-Host $line
}

Write-Log "=== Gemini d8fix test_novel Flash matrix start ==="
Write-Log "system_prompt=$Prompt"

$env:PYTHONUNBUFFERED = "1"

foreach ($model in $Models) {
    foreach ($setting in $Settings) {
        Write-Log "START model=$model split=$Split setting=$setting"
        & python -u eval/frontier_gemini.py `
            --split $Split `
            --model $model `
            --setting $setting `
            --thinking minimal `
            --system-prompt $Prompt
        $code = $LASTEXITCODE
        Write-Log "END model=$model setting=$setting exit=$code"
        if ($code -ne 0) {
            Write-Log "WARN non-zero exit; continuing (cache preserves progress)"
        }
    }
}

Write-Log "=== Flash matrix complete; attempting Pro zero_shot_d8fix ==="
Write-Log "START model=gemini-3.1-pro-preview setting=zero_shot thinkingBudget=128 workers=1"
& python -u scripts/phase1_gemini_eval.py `
    --models gemini-3.1-pro-preview `
    --splits test_novel `
    --settings zero_shot `
    --thinking-budget 128 `
    --workers 1 `
    --system-prompt $Prompt `
    --score
$proCode = $LASTEXITCODE
Write-Log "END Pro zero_shot_d8fix exit=$proCode"

Write-Log "=== Counting d8fix caches ==="
& python -u scripts/_count_d8fix_cache.py
Write-Log "=== Gemini d8fix test_novel batch complete ==="
exit 0
