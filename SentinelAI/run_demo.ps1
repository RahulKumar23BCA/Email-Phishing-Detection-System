# run_demo.ps1 — one-step demo runner for SentinelAI
# Usage: Open PowerShell, cd to this folder and run:
#   powershell -ExecutionPolicy Bypass -File .\run_demo.ps1

$root = Split-Path -Parent $MyInvocation.MyCommand.Definition
Set-Location $root

# Ensure venv exists
$venv = Join-Path $root ".venv"
$python = Join-Path $venv "Scripts\python.exe"
if (-not (Test-Path $python)) {
    Write-Host "Creating virtual environment..."
    python -m venv .venv
}

if (-not (Test-Path $python)) {
    Write-Host "Could not find Python in .venv. Make sure 'python' is on PATH." -ForegroundColor Red
    exit 1
}

Write-Host "Installing dependencies (if needed)..."
& $python -m pip install -r requirements.txt | Out-Null

# Start the Flask app and record PID
Write-Host "Starting SentinelAI..."
$proc = Start-Process -FilePath $python -ArgumentList "app.py" -WorkingDirectory $root -PassThru
Start-Sleep -Seconds 1
$pidFile = Join-Path $root "run_demo.pid"
Set-Content -Path $pidFile -Value $proc.Id

# Open default browser to the app
Start-Process "http://127.0.0.1:5000"
Write-Host "SentinelAI started (PID: $($proc.Id)). To stop: run .\stop_demo.ps1 or Remove-Item run_demo.pid and Stop-Process -Id <pid>" -ForegroundColor Green
