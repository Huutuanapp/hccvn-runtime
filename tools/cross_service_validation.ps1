#!/usr/bin/env pwsh
# Cross-Service Validation: Test policy-service and audit-service integration

param(
    [string]$BaseUrl = "http://127.0.0.1:18090",
    [string]$PolicyUrl = "http://127.0.0.1:18091",
    [string]$AuditUrl = "http://127.0.0.1:18092"
)

$Global:TestResults = @{
    TotalTests = 0
    PassedTests = 0
    FailedTests = 0
    Tests = @()
}

function Test-Endpoint {
    param(
        [string]$Name,
        [string]$Method,
        [string]$Url,
        [object]$Body,
        [int]$ExpectedStatus = 200
    )
    
    $Global:TestResults.TotalTests++
    
    try {
        $params = @{
            Uri = $Url
            Method = $Method
            ContentType = "application/json"
            ErrorAction = "Stop"
        }
        
        if ($Body) {
            $params["Body"] = ($Body | ConvertTo-Json -Depth 10)
        }
        
        $response = Invoke-WebRequest @params
        $statusCode = $response.StatusCode
        $responseBody = $response.Content | ConvertFrom-Json
        
        if ($statusCode -eq $ExpectedStatus) {
            $Global:TestResults.PassedTests++
            $result = "PASS"
            $status = "success"
        } else {
            $Global:TestResults.FailedTests++
            $result = "FAIL (Expected $ExpectedStatus, got $statusCode)"
            $status = "failed"
        }
    } catch {
        $Global:TestResults.FailedTests++
        $result = "FAIL: $($_.Exception.Message)"
        $status = "error"
        $responseBody = $null
    }
    
    $testRecord = @{
        Name = $Name
        Method = $Method
        Url = $Url
        Status = $status
        Result = $result
        Response = $responseBody
        Timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    }
    
    $Global:TestResults.Tests += $testRecord
    Write-Host "[$status] $Name"
    
    return $responseBody
}

# Test Policy Service
function Test-PolicyService {
    Write-Host "`n==============================================="
    Write-Host "POLICY SERVICE HEALTH"
    Write-Host "==============================================="
    
    Write-Host "`n[POLICY-01] Health Check"
    $healthResp = Test-Endpoint -Name "Policy Health" `
        -Method GET `
        -Url "$PolicyUrl/health" `
        -ExpectedStatus 200
    
    if ($healthResp -and $healthResp.status -eq "ok") {
        Write-Host "  Status: OK"
    }
}

# Test Audit Service
function Test-AuditService {
    Write-Host "`n==============================================="
    Write-Host "AUDIT SERVICE HEALTH"
    Write-Host "==============================================="
    
    Write-Host "`n[AUDIT-01] Health Check"
    $healthResp = Test-Endpoint -Name "Audit Health" `
        -Method GET `
        -Url "$AuditUrl/health" `
        -ExpectedStatus 200
    
    if ($healthResp -and $healthResp.status -eq "ok") {
        Write-Host "  Status: OK"
    }
}

# End-to-End Workflow Test
function Test-EndToEndFlow {
    Write-Host "`n==============================================="
    Write-Host "END-TO-END WORKFLOW TEST"
    Write-Host "==============================================="
    
    Write-Host "`n[E2E-01] UC-01: Register New Business"
    $registrationPayload = @{
        enterprise_name = "CrossSvc E2E Enterprise"
        enterprise_type = "COMPANY_LIMITED_LIABILITY"
        registered_address = "456 Tran Hung Dao, Hanoi"
        responsible_person_citizen_id = "0987654321098"
        submission_method = "PAPER"
        business_line_level_4_validated = $true
    }
    
    $regResp = Test-Endpoint -Name "UC-01 Register" `
        -Method POST `
        -Url "$BaseUrl/api/v1/business/registration/register" `
        -Body $registrationPayload `
        -ExpectedStatus 201
    
    if ($regResp -and $regResp.registration_id) {
        $Global:E2ERegID = $regResp.registration_id
        Write-Host "  Registration ID: $($Global:E2ERegID)"
    }
    
    Write-Host "`n[E2E-02] UC-02: Amend Registration"
    if ($Global:E2ERegID) {
        $amendPayload = @{
            registration_id = $Global:E2ERegID
            amendment_type = "GENERAL_INFO"
            change_date = (Get-Date -Format "yyyy-MM-dd")
            changes = @{
                enterprise_name = "CrossSvc E2E Enterprise - Updated"
            }
            submission_method = "PAPER"
        }
        
        $amendResp = Test-Endpoint -Name "UC-02 Amend" `
            -Method POST `
            -Url "$BaseUrl/api/v1/business/amendment/submit" `
            -Body $amendPayload `
            -ExpectedStatus 201
        
        if ($amendResp -and $amendResp.amendment_id) {
            $Global:E2EAmendID = $amendResp.amendment_id
            Write-Host "  Amendment ID: $($Global:E2EAmendID)"
        }
    } else {
        Write-Host "  [SKIPPED] Registration failed"
    }
    
    Write-Host "`n[E2E-03] UC-04: Authorize Representative"
    if ($Global:E2ERegID) {
        $authPayload = @{
            registration_id = $Global:E2ERegID
            representative_citizen_id = "0111111111111"
            full_name = "Nguyen Van Representative"
            date_of_birth = "1990-01-15"
            address = "789 Nguyen Hue Blvd, HCMC"
            phone = "0901234567"
            email = "rep@hccvn.gov.vn"
            authorized_by = "0987654321098"
        }
        
        $authResp = Test-Endpoint -Name "UC-04 Authorize" `
            -Method POST `
            -Url "$BaseUrl/api/v1/business/authorization/authorize" `
            -Body $authPayload `
            -ExpectedStatus 201
        
        if ($authResp -and $authResp.authorization_id) {
            $Global:E2EAuthID = $authResp.authorization_id
            Write-Host "  Authorization ID: $($Global:E2EAuthID)"
        }
    } else {
        Write-Host "  [SKIPPED] Registration failed"
    }
    
    Write-Host "`n[E2E-04] UC-03: Terminate Business"
    if ($Global:E2ERegID) {
        $termPayload = @{
            registration_id = $Global:E2ERegID
            dissolution_date = (Get-Date -Format "yyyy-MM-dd")
            termination_reason = "VOLUNTARY_DISSOLUTION"
            submitted_by = "0987654321098"
        }
        
        $termResp = Test-Endpoint -Name "UC-03 Terminate" `
            -Method POST `
            -Url "$BaseUrl/api/v1/business/termination/terminate" `
            -Body $termPayload `
            -ExpectedStatus 201
        
        if ($termResp -and $termResp.termination_id) {
            $Global:E2ETermID = $termResp.termination_id
            Write-Host "  Termination ID: $($Global:E2ETermID)"
        }
    } else {
        Write-Host "  [SKIPPED] Registration failed"
    }
}

# Print Summary
function Print-TestSummary {
    Write-Host "`n==============================================="
    Write-Host "TEST SUMMARY"
    Write-Host "==============================================="
    
    Write-Host "`nTotal Tests: $($Global:TestResults.TotalTests)"
    Write-Host "Passed: $($Global:TestResults.PassedTests)"
    Write-Host "Failed: $($Global:TestResults.FailedTests)"
    
    if ($Global:TestResults.FailedTests -gt 0) {
        Write-Host "`nFailed Tests:"
        $Global:TestResults.Tests | Where-Object { $_.Status -ne "success" } | ForEach-Object {
            Write-Host "  - $($_.Name): $($_.Result)"
        }
    }
    
    if ($Global:TestResults.PassedTests -eq $Global:TestResults.TotalTests) {
        Write-Host "`nResult: SUCCESS (All tests passed)"
    } else {
        Write-Host "`nResult: PARTIAL (Some tests failed)"
    }
    
    Write-Host "`nE2E Generated IDs:"
    $regIDDisplay = if ($Global:E2ERegID) { $Global:E2ERegID } else { "N/A" }
    $amendIDDisplay = if ($Global:E2EAmendID) { $Global:E2EAmendID } else { "N/A" }
    $authIDDisplay = if ($Global:E2EAuthID) { $Global:E2EAuthID } else { "N/A" }
    $termIDDisplay = if ($Global:E2ETermID) { $Global:E2ETermID } else { "N/A" }
    
    Write-Host "  Registration: $regIDDisplay"
    Write-Host "  Amendment:    $amendIDDisplay"
    Write-Host "  Authorization: $authIDDisplay"
    Write-Host "  Termination:  $termIDDisplay"
}

# Main
Write-Host "Cross-Service Validation Starting"
Write-Host "Business-Licensing: $BaseUrl"
Write-Host "Policy Service: $PolicyUrl"
Write-Host "Audit Service: $AuditUrl"

try {
    Test-PolicyService
    Test-AuditService
    Test-EndToEndFlow
    Print-TestSummary
} catch {
    Write-Host "Error: $($_.Exception.Message)"
}

Write-Host "`nValidation Complete"
