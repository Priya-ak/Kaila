$ProjectRoot = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath "$ProjectRoot\backend"

if (-not (Test-Path -LiteralPath ".venv")) {
    Write-Host "Creating virtual environment..." -ForegroundColor Cyan
    python -m venv .venv
}

$ActivateScript = "$ProjectRoot\backend\.venv\Scripts\Activate.ps1"
if (Test-Path -LiteralPath $ActivateScript) {
    & $ActivateScript
}

Write-Host "Installing dependencies..." -ForegroundColor Cyan
pip install -r requirements/base.txt -r requirements/dev.txt

Write-Host "Starting KAILA backend..." -ForegroundColor Cyan
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
