# Create Python 3.12 venv for GECX Run B (4090) and install the CUDA stack.
# Usage (from repo root):
#   powershell -ExecutionPolicy Bypass -File train\setup_venv.ps1

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
if (-not $Root) { $Root = (Get-Location).Path }
Set-Location $Root

$Py312 = "C:\python312\python.exe"
if (-not (Test-Path $Py312)) {
  Write-Error "Python 3.12 not found at $Py312. Install 3.12 or edit this script."
}

$Venv = Join-Path $Root "train\.venv"
if (-not (Test-Path $Venv)) {
  Write-Host "Creating venv at $Venv"
  & $Py312 -m venv $Venv
}

$Pip = Join-Path $Venv "Scripts\pip.exe"
$Python = Join-Path $Venv "Scripts\python.exe"

Write-Host "Upgrading pip/wheel..."
& $Python -m pip install --upgrade pip wheel setuptools

Write-Host "Installing Unsloth stack (may pull a CPU torch — we reinstall CUDA after)..."
& $Pip install --upgrade unsloth unsloth_zoo

Write-Host "Installing remaining requirements (soft; FLA handled next)..."
& $Pip install datasets accelerate peft trl "transformers>=5.0.0" sentencepiece protobuf huggingface_hub safetensors bitsandbytes numpy tqdm pyyaml

Write-Host "Reinstalling CUDA torch AFTER unsloth so we keep GPU wheels..."
& $Pip install --force-reinstall --no-deps torch torchvision --index-url https://download.pytorch.org/whl/cu128
# Ensure CUDA torch deps still present
& $Pip install --upgrade filelock typing-extensions sympy networkx jinja2 fsspec pillow

Write-Host "Installing flash-linear-attention (pure Python wheel)..."
& $Pip install --no-build-isolation "flash-linear-attention>=0.4.2"

Write-Host "Installing causal-conv1d (Windows often fails — continue and let check_env decide)..."
$cc = & $Pip install --no-build-isolation causal-conv1d 2>&1
Write-Host $cc
if ($LASTEXITCODE -ne 0) {
  Write-Warning "causal-conv1d failed to build. On native Windows this is common; use WSL2 Ubuntu for the fast path, or check whether Unsloth-bundled kernels satisfy check_env.py."
}

Write-Host ""
Write-Host "Verifying CUDA torch..."
& $Python -c "import torch; print('torch', torch.__version__, 'cuda', torch.cuda.is_available())"

Write-Host ""
Write-Host "Done. Activate with:"
Write-Host "  .\train\.venv\Scripts\Activate.ps1"
Write-Host "Then run:"
Write-Host "  python train\check_env.py"
Write-Host "  python train\freeze_template.py"
Write-Host "  python train\check_lora.py"
