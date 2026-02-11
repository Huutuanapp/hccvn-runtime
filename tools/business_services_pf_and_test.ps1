# ============================================================================
# 📄 Path: tools/business_services_pf_and_test.ps1
# EN: Port-forward business services, fetch OpenAPI, and run UC-01 test
# VI: Port-forward dịch vụ nghiệp vụ, lấy OpenAPI, và chạy test UC-01
# ============================================================================

param(
    [string]$Namespace = "hccvn-prod",
    [int]$BL_Local = 18090,   # business-licensing local port -> 8090 in cluster
    [int]$POL_Local = 18091,  # policy local port -> 8000 in cluster
    [int]$AUD_Local = 18092,  # audit local port -> 8000 in cluster
    [switch]$SkipPolicy,
    [switch]$SkipBusinessLicensing,
    [switch]$SkipAudit,
    [switch]$Verbose
)

$ErrorActionPreference = 'Stop'

function Write-Info($msg) { Write-Host "[INFO] $msg" -ForegroundColor Cyan }
function Write-Ok($msg)   { Write-Host "[ OK ] $msg" -ForegroundColor Green }
function Write-Warn($msg) { Write-Host "[WARN] $msg" -ForegroundColor Yellow }
function Write-Err($msg)  { Write-Host "[ERR ] $msg" -ForegroundColor Red }

# Resolve repository root (one level up from this script)
$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path

function Start-PortForward {
    param(
        [string]$Name,
        [string]$Namespace,
        [string]$Service,
        [int]$LocalPort,
        [int]$RemotePort
    )
    Write-Info "Starting port-forward for $Name on :$LocalPort -> :$RemotePort"
    $script = {
        param($ns,$svc,$l,$r)
        kubectl -n $ns port-forward svc/$svc "$l`:$r"
    }
    $job = Start-Job -ScriptBlock $script -ArgumentList @($Namespace,$Service,$LocalPort,$RemotePort)
    Start-Sleep -Seconds 2
    return $job
}

function Stop-JobSafe($job,$name) {
    if ($null -ne $job) {
        try {
            Stop-Job -Job $job -Force -ErrorAction SilentlyContinue | Out-Null
            Remove-Job -Job $job -Force -ErrorAction SilentlyContinue | Out-Null
            Write-Info "Stopped port-forward: $name"
        } catch {}
    }
}

$jobs = @{}

try {
    # 1) Start port-forwards
    if (-not $SkipBusinessLicensing) {
        $jobs.bl = Start-PortForward -Name "business-licensing" -Namespace $Namespace -Service "business-licensing" -LocalPort $BL_Local -RemotePort 8090
    }
    if (-not $SkipPolicy) {
        $jobs.pol = Start-PortForward -Name "policy" -Namespace $Namespace -Service "policy" -LocalPort $POL_Local -RemotePort 8000
    }
    if (-not $SkipAudit) {
        $jobs.aud = Start-PortForward -Name "audit" -Namespace $Namespace -Service "audit" -LocalPort $AUD_Local -RemotePort 8000
    }

    Start-Sleep -Seconds 2

    # 2) Health checks and OpenAPI fetches
    if (-not $SkipBusinessLicensing) {
        Write-Info "Checking business-licensing health..."
        $blHealth = Invoke-RestMethod -Method GET -Uri "http://127.0.0.1:$BL_Local/health" -TimeoutSec 5
        Write-Ok "business-licensing /health: $($blHealth | ConvertTo-Json -Compress)"

        Write-Info "Fetching business-licensing OpenAPI..."
        $blOpenApi = Invoke-RestMethod -Method GET -Uri "http://127.0.0.1:$BL_Local/openapi.json" -TimeoutSec 10
        $blPath = Join-Path -Path $RepoRoot -ChildPath "business_licensing_openapi.json"
        $blOpenApi | ConvertTo-Json -Depth 100 | Out-File -FilePath $blPath -Encoding UTF8
        Write-Ok "Saved OpenAPI: $blPath"
    }

    if (-not $SkipPolicy) {
        Write-Info "Checking policy-service health..."
        $polHealth = Invoke-RestMethod -Method GET -Uri "http://127.0.0.1:$POL_Local/health" -TimeoutSec 5
        Write-Ok "policy-service /health: $($polHealth | ConvertTo-Json -Compress)"

        Write-Info "Fetching policy-service OpenAPI..."
        $polOpenApi = Invoke-RestMethod -Method GET -Uri "http://127.0.0.1:$POL_Local/openapi.json" -TimeoutSec 10
        $polPath = Join-Path -Path $RepoRoot -ChildPath "policy_openapi.json"
        $polOpenApi | ConvertTo-Json -Depth 100 | Out-File -FilePath $polPath -Encoding UTF8
        Write-Ok "Saved OpenAPI: $polPath"
    }

    if (-not $SkipAudit) {
        Write-Info "Checking audit-service health..."
        $audHealth = Invoke-RestMethod -Method GET -Uri "http://127.0.0.1:$AUD_Local/health" -TimeoutSec 5
        Write-Ok "audit-service /health: $($audHealth | ConvertTo-Json -Compress)"

        Write-Info "Fetching audit-service OpenAPI..."
        $audOpenApi = Invoke-RestMethod -Method GET -Uri "http://127.0.0.1:$AUD_Local/openapi.json" -TimeoutSec 10
        $audPath = Join-Path -Path $RepoRoot -ChildPath "audit_openapi.json"
        $audOpenApi | ConvertTo-Json -Depth 100 | Out-File -FilePath $audPath -Encoding UTF8
        Write-Ok "Saved OpenAPI: $audPath"
    }

    # 3) UC-01 sample request against business-licensing
    if (-not $SkipBusinessLicensing) {
        Write-Info "UC-01: Posting sample registration to business-licensing..."
        $ts = Get-Date -Format "yyyyMMdd-HHmmss"
        $payload = @{
            enterprise_name = "Sample Tech Corp $ts"
            enterprise_type = "COMPANY_LIMITED_LIABILITY"
            registered_address = "123 Business Street, HCMC, Vietnam"
            responsible_person_citizen_id = "012345678901"
            responsible_person_full_name = "Nguyen Van A"
            submission_method = "PAPER"
            business_line_level_4_validated = $true
        }
        try {
            $json = $payload | ConvertTo-Json -Depth 10
            $resp = Invoke-WebRequest -Method POST -Uri "http://127.0.0.1:$BL_Local/api/v1/business/registration/register" -Body $json -ContentType "application/json" -TimeoutSec 15 -ErrorAction Stop
            $respObj = $resp.Content | ConvertFrom-Json
            Write-Ok ("UC-01 registration created: registration_id=$($respObj.registration_id), status=$($respObj.status)")
        } catch {
            $status = try { $_.Exception.Response.StatusCode.value__ } catch { 0 }
            $body = try { (New-Object System.IO.StreamReader($_.Exception.Response.GetResponseStream())).ReadToEnd() } catch { "" }
            Write-Err ("UC-01 registration failed: Status $status | Body: $body")
        }
    }
}
catch {
    Write-Err $_.Exception.Message
}
finally {
    # 4) Cleanup port-forwards
    Stop-JobSafe $jobs.bl "business-licensing"
    Stop-JobSafe $jobs.pol "policy"
    Stop-JobSafe $jobs.aud "audit"
}

Write-Host ""; Write-Ok "Done."
