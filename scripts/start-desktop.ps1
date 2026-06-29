$ProjectRoot = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $ProjectRoot

if (-not (Test-Path -LiteralPath "$ProjectRoot\frontend\node_modules")) {
    Write-Host "Installing frontend dependencies..." -ForegroundColor Cyan
    Set-Location -LiteralPath "$ProjectRoot\frontend"
    npm install
    Set-Location -LiteralPath $ProjectRoot
}

Write-Host "Starting KAILA desktop..." -ForegroundColor Cyan
npm install -g @tauri-apps/cli
Set-Location -LiteralPath $ProjectRoot
npx tauri dev
