# ============================================================================
# 📄 Path: tools/comprehensive_uc_test.ps1
# EN: Comprehensive UC-01 through UC-04 API testing
# VI: Kiểm thử API toàn diện UC-01 đến UC-04
# ============================================================================

param(
    [int]$Port = 18090,
    [string]$Namespace = "hccvn-prod",
    [switch]$RunUC01,
    [switch]$RunUC02,
    [switch]$RunUC03,
    [switch]$RunUC04,
    [switch]$RunAll = $true
)

$ErrorActionPreference = 'Continue'

function Write-Title($m) { Write-Host "`n=== $m ===" -ForegroundColor Magenta }
function Write-Info($m) { Write-Host "[INFO] $m" -ForegroundColor Cyan }
function Write-Ok($m)   { Write-Host "[ OK ] $m" -ForegroundColor Green }
function Write-Warn($m) { Write-Host "[WARN] $m" -ForegroundColor Yellow }
function Write-Err($m)  { Write-Host "[ERR ] $m" -ForegroundColor Red }

$Global:TestResults = @()

function Test-Endpoint {
    param(
        [string]$Name,
        [string]$Method,
        [string]$Uri,
        [hashtable]$Payload,
        [int]$ExpectedStatus = 200
    )
    
    $result = @{ Name = $Name; Success = $false; Status = 0; Response = $null; Error = $null }
    
    try {
        $json = $Payload | ConvertTo-Json -Depth 10
        $resp = Invoke-WebRequest -Method $Method -Uri $Uri -Body $json -ContentType "application/json" -TimeoutSec 15 -ErrorAction Stop
        $result.Status = $resp.StatusCode
        $result.Response = $resp.Content | ConvertFrom-Json
        $result.Success = $resp.StatusCode -in @($ExpectedStatus, 200, 201)
        if ($result.Success) { Write-Ok "$Name - Status $($resp.StatusCode)" } else { Write-Warn "$Name - Status $($resp.StatusCode)" }
    } catch {
        $result.Status = try { $_.Exception.Response.StatusCode.value__ } catch { 0 }
        try { $result.Error = (New-Object System.IO.StreamReader($_.Exception.Response.GetResponseStream())).ReadToEnd() } catch { }
        Write-Err "$Name - Status $($result.Status): $($result.Error)"
    }
    
    $Global:TestResults += $result
    return $result
}

# Get timestamp for unique IDs
$ts = Get-Date -Format "yyyyMMdd-HHmmss"

Write-Title "Phase 6: Comprehensive UC API Testing"
Write-Info "Target: business-licensing on :$Port"
Write-Info "Timestamp: $ts"

if ($RunUC01 -or $RunAll) {
    Write-Title "UC-01: Business Registration (New Enterprise)"
    
    $uc01_payload = @{
        enterprise_name = "Startup Corp $ts"
        enterprise_type = "COMPANY_LIMITED_LIABILITY"
        registered_address = "100 Innovation Way, HCMC"
        responsible_person_citizen_id = "111111111111"
        responsible_person_full_name = "Founder One"
        submission_method = "PAPER"
        business_line_level_4_validated = $true
    }
    
    $uc01_result = Test-Endpoint -Name "POST /api/v1/business/registration/register" `
        -Method POST `
        -Uri "http://127.0.0.1:$Port/api/v1/business/registration/register" `
        -Payload $uc01_payload `
        -ExpectedStatus 201
    
    if ($uc01_result.Success -and $uc01_result.Response.registration_id) {
        $Global:RegID = $uc01_result.Response.registration_id
        Write-Ok "Registered: $($Global:RegID)"
    }
}

if ($RunUC02 -or $RunAll) {
    Write-Title "UC-02: Business Amendment (Change Owner)"
    
    if (-not $Global:RegID) {
        Write-Warn "Skipping UC-02: No registration ID from UC-01"
    } else {
        $uc02_payload = @{
            registration_id = $Global:RegID
            amendment_type = "GENERAL_INFO"
            change_date = (Get-Date).ToString("yyyy-MM-dd")
            changes = @{
                enterprise_name = "Updated Corp Name $ts"
            }
            submission_method = "PAPER"
        }
        
        $uc02_result = Test-Endpoint -Name "POST /api/v1/business/amendment/submit" `
            -Method POST `
            -Uri "http://127.0.0.1:$Port/api/v1/business/amendment/submit" `
            -Payload $uc02_payload `
            -ExpectedStatus 201
        
        if ($uc02_result.Success -and $uc02_result.Response.amendment_id) {
            $Global:AmendID = $uc02_result.Response.amendment_id
            Write-Ok "Amendment: $($Global:AmendID)"
        }
    }
}

if ($RunUC03 -or $RunAll) {
    Write-Title "UC-03: Business Termination (Dissolution)"
    
    if (-not $Global:RegID) {
        Write-Warn "Skipping UC-03: No registration ID from UC-01"
    } else {
        $uc03_payload = @{
            registration_id = $Global:RegID
            dissolution_date = (Get-Date -UFormat "%Y-%m-%d")
            termination_reason = "VOLUNTARY_DISSOLUTION"
            submission_method = "PAPER"
            submitted_by = "Legal Officer"
        }
        
        $uc03_result = Test-Endpoint -Name "POST /api/v1/business/termination/terminate" `
            -Method POST `
            -Uri "http://127.0.0.1:$Port/api/v1/business/termination/terminate" `
            -Payload $uc03_payload `
            -ExpectedStatus 201
        
        if ($uc03_result.Success -and $uc03_result.Response.termination_id) {
            $Global:TermID = $uc03_result.Response.termination_id
            Write-Ok "Termination: $($Global:TermID)"
        }
    }
}

if ($RunUC04 -or $RunAll) {
    Write-Title "UC-04: Representative Authorization"
    
    if (-not $Global:RegID) {
        Write-Warn "Skipping UC-04: No registration ID from UC-01"
    } else {
        $uc04_payload = @{
            registration_id = $Global:RegID
            representative_citizen_id = "222222222222"
            representative_full_name = "Legal Representative"
            representative_date_of_birth = "1985-01-01"
            representative_address = "200 Representative Lane, HCMC"
            representative_phone = "+84901234567"
            representative_email = "rep@company.vn"
            submission_method = "PAPER"
            authorized_by = "111111111111"
        }
        
        $uc04_result = Test-Endpoint -Name "POST /api/v1/business/authorization/authorize" `
            -Method POST `
            -Uri "http://127.0.0.1:$Port/api/v1/business/authorization/authorize" `
            -Payload $uc04_payload `
            -ExpectedStatus 201
        
        if ($uc04_result.Success -and $uc04_result.Response.authorization_id) {
            $Global:AuthID = $uc04_result.Response.authorization_id
            Write-Ok "Authorization: $($Global:AuthID)"
        }
    }
}

# Summary
Write-Title "Test Results Summary"
$passed = ($Global:TestResults | Where-Object { $_.Success }).Count
$total = $Global:TestResults.Count
Write-Host "Passed: $passed/$total" -ForegroundColor $(if ($passed -eq $total) { "Green" } else { "Yellow" })

if ($passed -lt $total) {
    Write-Host "`nFailed Tests:" -ForegroundColor Red
    $Global:TestResults | Where-Object { -not $_.Success } | ForEach-Object {
        Write-Host "  - $($_.Name): Status $($_.Status)"
    }
}

Write-Host ""
Write-Ok "Phase 6 API Testing Complete"
