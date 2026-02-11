param(
    [int]$Port = 18090
)

$ErrorActionPreference = 'Stop'
function Write-Info($m){Write-Host "[INFO] $m" -ForegroundColor Cyan}
function Write-Err($m){Write-Host "[ERR ] $m" -ForegroundColor Red}

$ts = Get-Date -Format "yyyyMMdd-HHmmss"
$payload = @{
    enterprise_name = "Cty TNHH Debug $ts"
    enterprise_type = "COMPANY_LIMITED_LIABILITY"
    registered_address = "HCMC"
    responsible_person_citizen_id = "012345678901"
    responsible_person_full_name = "Nguyen Van A"
    submission_method = "PAPER"
    business_line_level_4_validated = $true
}

try {
    $json = $payload | ConvertTo-Json -Depth 10
    Write-Info "POST /api/v1/business/registration/register"
    $resp = Invoke-WebRequest -Method POST -Uri "http://127.0.0.1:$Port/api/v1/business/registration/register" -Body $json -ContentType "application/json" -TimeoutSec 15 -ErrorAction Stop
    Write-Host "Status: $($resp.StatusCode)"
    Write-Host $resp.Content
} catch {
    $status = try { $_.Exception.Response.StatusCode.value__ } catch { 0 }
    $body = try { (New-Object System.IO.StreamReader($_.Exception.Response.GetResponseStream())).ReadToEnd() } catch { "" }
    Write-Err "Status: $status"
    if ($body) { Write-Host $body }
}