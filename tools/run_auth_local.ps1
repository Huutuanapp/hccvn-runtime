param(
    [switch]$DisableSubscriber = $true,
    [int]$Port = 8010,
    [string]$HostAddress = "127.0.0.1"
)

$ErrorActionPreference = "Stop"

# Resolve paths - use fully qualified path resolution
$scriptPath = $PSCommandPath
if (-not $scriptPath) { $scriptPath = $MyInvocation.MyCommand.Path }
$repoRoot = Split-Path -Parent (Split-Path -Parent $scriptPath)
$serviceDir = Join-Path $repoRoot "services\auth-service"
$venvPython = Join-Path $repoRoot ".venv\Scripts\python.exe"
${null} = New-Item -ItemType Directory -Force -Path (Join-Path $repoRoot "tmp")
$pidFile = Join-Path $repoRoot "tmp\auth_service.pid"

if (-not (Test-Path $venvPython)) {
    Write-Error "Python venv not found at $venvPython. Activate or create .venv first."
}

# Ensure PYTHONPATH so 'app' is importable
$env:PYTHONPATH = $serviceDir
if ($DisableSubscriber) { $env:SUBSCRIBER_ENABLED = "false" }

Write-Host "[run_auth_local] Using PYTHONPATH=$env:PYTHONPATH"
if ($DisableSubscriber) { Write-Host "[run_auth_local] SUBSCRIBER_ENABLED=false" }

# Launch Uvicorn in a detached window so it doesn't exit with the shell
$arguments = @(
    "-m", "uvicorn",
    "app.main:app",
    "--host", $HostAddress,
    "--port", "$Port",
    "--reload"
)

Write-Host "[run_auth_local] Starting: $venvPython $($arguments -join ' ')"
$proc = Start-Process -FilePath $venvPython -ArgumentList $arguments -WorkingDirectory $serviceDir -PassThru
Set-Content -LiteralPath $pidFile -Value $proc.Id
$url = "http://${HostAddress}:${Port}/health"
Write-Host "[run_auth_local] Uvicorn started (PID=$($proc.Id)). Try: $url"
