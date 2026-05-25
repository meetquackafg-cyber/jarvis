param([switch]$Silent)

$ErrorActionPreference = "Stop"
$cfg = "$PSScriptRoot\config.json"
$jarvisDir = $PSScriptRoot

Write-Host "╔════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║  JARVIS - Setup & Install  ║" -ForegroundColor Cyan
Write-Host "╚════════════════════════════╝" -ForegroundColor Cyan
Write-Host ""

# Install Python if missing
try { python --version 2>$null } catch {
    Write-Host "[*] Python not found. Installing Python..." -ForegroundColor Yellow
    winget install --id Python.Python.3.11 --accept-source-agreements --accept-package-agreements -h 2>$null
    # Refresh PATH
    $env:Path = [Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [Environment]::GetEnvironmentVariable("Path", "User")
    refreshenv 2>$null
}

# Install dependencies
Write-Host "[*] Installing Python packages..." -ForegroundColor Green
pip install -q -r "$jarvisDir\requirements.txt" 2>$null

# Create desktop shortcut if it doesn't exist
$wshell = New-Object -ComObject WScript.Shell
$shortcut = $wshell.CreateShortcut([Environment]::GetFolderPath("Desktop") + "\JARVIS.lnk")
$shortcut.TargetPath = "powershell.exe"
$shortcut.Arguments = "-NoProfile -ExecutionPolicy Bypass -File ""$jarvisDir\run.ps1"""
$shortcut.WorkingDirectory = $jarvisDir
$shortcut.Save()

Write-Host ""
Write-Host "[✓] JARVIS setup complete!" -ForegroundColor Green
Write-Host "    Run JARVIS from the desktop shortcut or run.ps1" -ForegroundColor Gray
Write-Host "    Open http://127.0.0.1:8765 in your browser" -ForegroundColor Gray
