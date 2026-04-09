# stop_demo.ps1 — stop the demo started with run_demo.ps1
# Usage: powershell -ExecutionPolicy Bypass -File .\stop_demo.ps1

$root = Split-Path -Parent $MyInvocation.MyCommand.Definition
$pidFile = Join-Path $root "run_demo.pid"
if (-not (Test-Path $pidFile)) {
    Write-Host "No run_demo.pid found. Provide PID as first argument or locate Python process." -ForegroundColor Yellow
    if ($args.Length -ge 1) {
        $pid = [int]$args[0]
        Stop-Process -Id $pid -Force -ErrorAction SilentlyContinue
        Write-Host "SentinelAI process $pid stopped." -ForegroundColor Green
    } else {
        Write-Host "No PID provided. Nothing to stop." -ForegroundColor Yellow
    }
    exit 0
}

$pid = Get-Content $pidFile | Out-String
$pid = $pid.Trim()
if ($pid -and [int]::TryParse($pid, [ref]0)) {
    Try {
        Stop-Process -Id ([int]$pid) -Force -ErrorAction Stop
        Write-Host "SentinelAI process $pid stopped." -ForegroundColor Green
    } Catch {
        Write-Host "Failed to stop process $pid — it may have already exited." -ForegroundColor Yellow
    }
}

Remove-Item $pidFile -ErrorAction SilentlyContinue
