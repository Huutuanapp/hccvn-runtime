$ErrorActionPreference = "Stop"

$scriptPath = $PSCommandPath
if (-not $scriptPath) { $scriptPath = $MyInvocation.MyCommand.Path }
$repoRoot = Split-Path -Parent (Split-Path -Parent $scriptPath)
$pidFile = Join-Path $repoRoot "tmp\auth_service.pid"

if (-not (Test-Path $pidFile)) {
    Write-Warning "PID file not found: $pidFile. Nothing to stop."
    return
}

$pid = $null
try {
    $pid = (Get-Content -LiteralPath $pidFile -TotalCount 1 -ErrorAction Stop).Trim()
} catch {
    Write-Warning "Unable to read PID file: $pidFile. $_"
    return
}
if ([string]::IsNullOrWhiteSpace($pid)) {
    Write-Warning "PID file empty; nothing to stop."
    return
}

try {
    $p = Get-Process -Id $pid -ErrorAction Stop
    Write-Host "[stop_auth_local] Stopping PID=$pid ..."
    $p | Stop-Process -Force
    Remove-Item -LiteralPath $pidFile -ErrorAction SilentlyContinue
    Write-Host "[stop_auth_local] Stopped."
} catch {
    Write-Warning "Process $pid not found; cleaning up PID file."
    Remove-Item -LiteralPath $pidFile -ErrorAction SilentlyContinue
}
