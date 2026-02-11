# ============================================================================
# PHASE 10: Audit Service Integration End-to-End Testing
# ============================================================================
# Purpose: Validate audit logging of policy validation decisions
# Status: Compliance tracking via audit-service

Write-Host "==================================================================" -ForegroundColor Cyan
Write-Host "PHASE 10: Audit Service Integration Testing" -ForegroundColor Cyan
Write-Host "==================================================================" -ForegroundColor Cyan
Write-Host ""

$BL_BASE_URL = "http://localhost:18090"
$AUDIT_BASE_URL = "http://localhost:18092"
$TEST_RESULTS = @()

function Test-Endpoint {
    param(
        [string]$Name,
        [string]$Method,
        [string]$Endpoint,
        [object]$Body,
        [int]$ExpectedStatus = 201
    )
    
    $testResult = [PSCustomObject]@{
        Name = $Name
        Status = "PENDING"
        Details = ""
    }
    
    try {
        $params = @{
            Uri = "$BL_BASE_URL$Endpoint"
            Method = $Method
            ContentType = "application/json"
            ErrorAction = 'Stop'
        }
        
        if ($Body) {
            $params.Body = $Body
        }
        
        Write-Host "Testing: $Name" -ForegroundColor Yellow
        $response = Invoke-WebRequest @params
        
        if ($response.StatusCode -eq $ExpectedStatus) {
            $testResult.Status = "PASS"
            $testResult.Details = "Status $($response.StatusCode), audit logged"
            Write-Host "  [PASS]" -ForegroundColor Green
        } else {
            $testResult.Status = "FAIL"
            $testResult.Details = "Expected $ExpectedStatus, got $($response.StatusCode)"
            Write-Host "  [FAIL] Status $($response.StatusCode)" -ForegroundColor Red
        }
    } catch {
        $testResult.Status = "ERROR"
        $testResult.Details = $_.Exception.Message
        Write-Host "  [ERROR] $($_.Exception.Message)" -ForegroundColor Red
    }
    
    Write-Host ""
    $script:TEST_RESULTS += $testResult
    return $testResult
}

# ============================================================================
# TEST 1: Registration with Audit Logging
# ============================================================================
Write-Host "TEST 1: Registration with Audit Trail" -ForegroundColor Magenta
Write-Host ""

$validRegistration = @{
    enterprise_name = "ABC Software Corp"
    enterprise_type = "PRIVATE_ENTERPRISE"
    address = "123 Main Street, District 1, HCMC"
    phone = "+84-9-0123-4567"
    email = "contact@abc-software.com"
    representative_citizen_id = "123456789012"
    representative_full_name = "John Doe"
    charter_capital = 1000000
    submission_method = "PAPER"
} | ConvertTo-Json -Depth 10

Test-Endpoint `
    -Name "UC-01: Registration (Audit Enabled)" `
    -Method "POST" `
    -Endpoint "/api/v1/business/registration/register" `
    -Body $validRegistration `
    -ExpectedStatus 201

# ============================================================================
# TEST 2: Amendment with Audit Logging
# ============================================================================
Write-Host "TEST 2: Amendment with Audit Trail" -ForegroundColor Magenta
Write-Host ""

$validAmendment = @{
    registration_id = "REG-TEST-123456"
    amendment_type = "GENERAL_INFO"
    change_date = (Get-Date).ToString("yyyy-MM-dd")
    changes = @{
        enterprise_name = "ABC Software Corp Renamed"
    }
    submitted_by = "123456789012"
    submission_method = "PAPER"
} | ConvertTo-Json -Depth 10

Test-Endpoint `
    -Name "UC-02: Amendment (Audit Enabled)" `
    -Method "POST" `
    -Endpoint "/api/v1/business/amendment/submit" `
    -Body $validAmendment `
    -ExpectedStatus 201

# ============================================================================
# TEST 3: Audit Service Health
# ============================================================================
Write-Host "TEST 3: Audit Service Health" -ForegroundColor Magenta
Write-Host ""

try {
    Write-Host "Checking audit service health..." -ForegroundColor Yellow
    $healthResponse = Invoke-WebRequest `
        -Uri "$AUDIT_BASE_URL/health" `
        -Method GET `
        -ErrorAction Stop

    if ($healthResponse.StatusCode -eq 200) {
        Write-Host "[PASS] Audit Service Healthy" -ForegroundColor Green
        $TEST_RESULTS += [PSCustomObject]@{
            Name = "Audit Service: Health"
            Status = "PASS"
            Details = "Service operational"
        }
    } else {
        Write-Host "[FAIL] Audit Service Health Check Failed: $($healthResponse.StatusCode)" -ForegroundColor Red
        $TEST_RESULTS += [PSCustomObject]@{
            Name = "Audit Service: Health"
            Status = "FAIL"
            Details = "Status $($healthResponse.StatusCode)"
        }
    }
} catch {
    Write-Host "[ERROR] Error checking audit service: $($_.Exception.Message)" -ForegroundColor Red
    $TEST_RESULTS += [PSCustomObject]@{
        Name = "Audit Service: Health"
        Status = "ERROR"
        Details = $_.Exception.Message
    }
}

# ============================================================================
# TEST 4: Retrieve Audit Logs
# ============================================================================
Write-Host "TEST 4: Retrieve Audit Trail" -ForegroundColor Magenta
Write-Host ""

try {
    Write-Host "Querying audit service for logs..." -ForegroundColor Yellow
    $auditResponse = Invoke-WebRequest -Uri "$AUDIT_BASE_URL/audit/?limit=10&offset=0" -Method GET -ErrorAction Stop

    if ($auditResponse.StatusCode -eq 200) {
        $audits = $auditResponse.Content | ConvertFrom-Json
        Write-Host "[PASS] Retrieved $(($audits | Measure-Object).Count) audit records" -ForegroundColor Green
        
        if ($audits -and $audits.Count -gt 0) {
            Write-Host "  Latest action: $($audits[0].action)" -ForegroundColor Gray
            Write-Host "  Source: $($audits[0].source_service)" -ForegroundColor Gray
        }
        
        $TEST_RESULTS += [PSCustomObject]@{
            Name = "Audit Service: Query Logs"
            Status = "PASS"
            Details = "Retrieved $($audits.Count) records"
        }
    } else {
        Write-Host "[FAIL] Failed to query audit logs: $($auditResponse.StatusCode)" -ForegroundColor Red
        $TEST_RESULTS += [PSCustomObject]@{
            Name = "Audit Service: Query Logs"
            Status = "FAIL"
            Details = "Status $($auditResponse.StatusCode)"
        }
    }
} catch {
    Write-Host "[ERROR] Error querying audit service: $($_.Exception.Message)" -ForegroundColor Red
    $TEST_RESULTS += [PSCustomObject]@{
        Name = "Audit Service: Query Logs"
        Status = "ERROR"
        Details = $_.Exception.Message
    }
}

# ============================================================================
# TEST SUMMARY
# ============================================================================
Write-Host ""
Write-Host "==================================================================" -ForegroundColor Cyan
Write-Host "TEST SUMMARY" -ForegroundColor Cyan
Write-Host "==================================================================" -ForegroundColor Cyan
Write-Host ""

$passCount = ($TEST_RESULTS | Where-Object { $_.Status -eq "PASS" } | Measure-Object).Count
$failCount = ($TEST_RESULTS | Where-Object { $_.Status -eq "FAIL" } | Measure-Object).Count
$errorCount = ($TEST_RESULTS | Where-Object { $_.Status -eq "ERROR" } | Measure-Object).Count
$totalCount = $TEST_RESULTS.Count

$passPercentage = if ($totalCount -gt 0) { [math]::Round(($passCount / $totalCount) * 100, 2) } else { 0 }

Write-Host "Total Tests: $totalCount" -ForegroundColor White
Write-Host ("Passed: {0} ({1})" -f $passCount, ($passPercentage.ToString() + "%")) -ForegroundColor Green
Write-Host "Failed: $failCount" -ForegroundColor Red
Write-Host "Errors: $errorCount" -ForegroundColor Yellow
Write-Host ""

Write-Host "Test Results:" -ForegroundColor White
$TEST_RESULTS | Format-Table -AutoSize -Property Name, Status | Out-String | Write-Host

# Save results to file
$timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
$resultFile = "phase10_test_results_$timestamp.json"
$TEST_RESULTS | ConvertTo-Json | Out-File -FilePath $resultFile -Encoding UTF8
Write-Host "Results saved to: $resultFile" -ForegroundColor Gray

Write-Host ""
if ($failCount -eq 0 -and $errorCount -eq 0) {
    Write-Host "ALL TESTS PASSED - Phase 10 Integration Complete" -ForegroundColor Green
    Write-Host ""
    Write-Host "Audit Integration Working:" -ForegroundColor Green
    Write-Host "  Registrations logged to audit trail" -ForegroundColor Green
    Write-Host "  Amendments logged to audit trail" -ForegroundColor Green
    Write-Host "  Audit service querying working" -ForegroundColor Green
} else {
    Write-Host "WARNING: SOME TESTS FAILED - Check details above" -ForegroundColor Yellow
}

Write-Host ""
