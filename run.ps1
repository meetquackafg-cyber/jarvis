# JARVIS Launcher
$jarvisDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Write-Host "╔════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║    JARVIS AI Assistant     ║" -ForegroundColor Cyan
Write-Host "╚════════════════════════════╝" -ForegroundColor Cyan

$cfg = "$jarvisDir\config.json"
if (-not (Test-Path $cfg)) {
    Write-Host "[!] Config missing at $cfg" -ForegroundColor Red
    exit 1
}
$apiKey = (Get-Content $cfg -Raw | ConvertFrom-Json).openrouter_api_key
if ([string]::IsNullOrEmpty($apiKey)) {
    Write-Host "[!] Set your OpenRouter API key in config.json" -ForegroundColor Yellow
    Write-Host "    Get one at: https://openrouter.ai/keys" -ForegroundColor Gray
    exit 1
}
$env:OPENROUTER_API_KEY = $apiKey
$env:PYTHONUNBUFFERED = "1"

Write-Host "[*] Installing deps..." -ForegroundColor Gray
pip install -q -r "$jarvisDir\requirements.txt" 2>$null

Write-Host "[*] Starting JARVIS server..." -ForegroundColor Green
Write-Host "    Open http://127.0.0.1:8765 in your browser" -ForegroundColor Green
Write-Host "    Press Ctrl+C to stop" -ForegroundColor Gray

Set-Location $jarvisDir
python -m uvicorn backend.server:app --host 127.0.0.1 --port 8765 --reload --log-level info
