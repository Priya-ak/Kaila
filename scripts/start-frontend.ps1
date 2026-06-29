$ProjectRoot = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath "$ProjectRoot\frontend"

if (-not (Test-Path -LiteralPath "node_modules")) {
    Write-Host "Installing dependencies..." -ForegroundColor Cyan
    npm install
}

Write-Host "Starting KAILA frontend..." -ForegroundColor Cyan
npm run dev
