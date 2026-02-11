# ============================================================================
# PHASE 9: Policy Integration End-to-End Testing - Version 2
# ============================================================================
# Fixed schema: business_line_level_4_codes field, control_method in beneficial_owners

Write-Host "==================================================================" -ForegroundColor Cyan
Write-Host "PHASE 9: Policy Integration End-to-End Testing" -ForegroundColor Cyan
Write-Host "==================================================================" -ForegroundColor Cyan
Write-Host ""

# Configuration
$BL_BASE_URL = "http://localhost:18090"
$POLICY_BASE_URL = "http://localhost:18091"
$TEST_RESULTS = @()

function Test-Endpoint {
    param(
        [string]$Name,
        [string]$Method,
        [string]$Endpoint,
        [object]$Body,
        [hashtable]$Headers = @{},
        [int]$ExpectedStatus = 200
    )
    
    $url = "$BL_BASE_URL$Endpoint"
    $testResult = [PSCustomObject]@{
        Name = $Name
        Status = "PENDING"
        Details = ""
        Duration = 0
    }
    
    try {
        $sw = [System.Diagnostics.Stopwatch]::StartNew()
        
        $params = @{
            Uri = $url
            Method = $Method
            ContentType = "application/json"
            Headers = $Headers
            SkipHttpErrorCheck = $true
        }
        
        if ($Body) {
            $params.Body = $Body
        }
        
        Write-Host "Testing: $Name" -ForegroundColor Yellow
        Write-Host "  URL: $Method $url" -ForegroundColor Gray
        
        $response = Invoke-WebRequest @params
        $sw.Stop()
        
        Write-Host "  Status: $($response.StatusCode)" -ForegroundColor Gray
        
        if ($response.StatusCode -eq $ExpectedStatus) {
            $testResult.Status = "PASS"
            $testResult.Details = "Status: $($response.StatusCode)"
            Write-Host "  ✓ PASS - Status $($response.StatusCode)" -ForegroundColor Green
        } else {
            $testResult.Status = "FAIL"
            $testResult.Details = "Expected $ExpectedStatus, got $($response.StatusCode)"
            Write-Host "  ✗ FAIL - Expected $ExpectedStatus, got $($response.StatusCode)" -ForegroundColor Red
        }
        
        if ($response.Content) {
            try {
                $content = $response.Content | ConvertFrom-Json
                $testResult.Details += " | $($content | ConvertTo-Json -Depth 1 | Select-Object -First 200)"
            } catch { }
        }
        
        $testResult.Duration = $sw.ElapsedMilliseconds
    } catch {
        $testResult.Status = "ERROR"
        $testResult.Details = $_.Exception.Message
        Write-Host "  ✗ ERROR - $($_.Exception.Message)" -ForegroundColor Red
    }
    
    Write-Host ""
    $TEST_RESULTS += $testResult
    return $testResult
}

# ============================================================================
# TEST 1: Valid Registration 
# ============================================================================
Write-Host "TEST 1: Valid Registration with Policy Validation" -ForegroundColor Magenta
Write-Host "Purpose: Register valid business with proper schema" -ForegroundColor Gray
Write-Host ""

$validRegistration = @{
    enterprise_name = "Công Ty TNHH Phát Triển Phần Mềm"
    enterprise_type = "PRIVATE_ENTERPRISE"
    address = "123 Đường Lê Lợi, Quận 1, TP HCM"
    phone = "+84901234567"
    email = "contact@phat-trien.vn"
    representative_citizen_id = "123456789012"
    representative_full_name = "Nguyễn Văn A"
    business_lines = @("6311")
    business_line_level_4_codes = @("6311")
    charter_capital = 1000000.00
    business_line_level_4_validated = $true
    submission_method = "PAPER"
} | ConvertTo-Json -Depth 10

Test-Endpoint `
    -Name "UC-01: Valid Registration" `
    -Method "POST" `
    -Endpoint "/api/v1/business/registration/register" `
    -Body $validRegistration `
    -ExpectedStatus 201

# ============================================================================
# TEST 2: Registration with Electronic Submission
# ============================================================================
Write-Host "TEST 2: Registration with Electronic Submission" -ForegroundColor Magenta
Write-Host "Purpose: E-auth with OTP authentication" -ForegroundColor Gray
Write-Host ""

$eAuthRegistration = @{
    enterprise_name = "Công Ty TNHH Công Nghệ Số"
    enterprise_type = "PRIVATE_ENTERPRISE"
    address = "789 Đường Trần Hưng Đạo, Quận 5, TP HCM"
    phone = "+84912345678"
    email = "eauth@test.vn"
    representative_citizen_id = "345678901234"
    representative_full_name = "Lê Văn C"
    business_lines = @("6201")
    business_line_level_4_codes = @("6201")
    charter_capital = 2000000.00
    business_line_level_4_validated = $true
    submission_method = "ELECTRONIC"
    authentication_data = @{
        authentication_method = "OTP"
        authentication_token = "test-otp-token-12345"
    }
} | ConvertTo-Json -Depth 10

Test-Endpoint `
    -Name "UC-01: Electronic Submission with E-Auth" `
    -Method "POST" `
    -Endpoint "/api/v1/business/registration/register" `
    -Body $eAuthRegistration `
    -ExpectedStatus 201

# ============================================================================
# TEST 3: Registration with Beneficial Owners
# ============================================================================
Write-Host "TEST 3: Registration with Beneficial Owners (VAL-026)" -ForegroundColor Magenta
Write-Host "Purpose: Policy service should validate beneficial owner constraints" -ForegroundColor Gray
Write-Host ""

$beneficialOwnerRegistration = @{
    enterprise_name = "Công Ty TNHH Đầu Tư Kinh Tế"
    enterprise_type = "PRIVATE_ENTERPRISE"
    address = "321 Đường Bạch Đằng, Quận 4, TP HCM"
    phone = "+84913456789"
    email = "beneficial@test.vn"
    representative_citizen_id = "456789012345"
    representative_full_name = "Phạm Văn D"
    business_lines = @("6420")
    business_line_level_4_codes = @("6420")
    charter_capital = 3000000.00
    business_line_level_4_validated = $true
    submission_method = "PAPER"
    beneficial_owners = @(
        @{
            name = "Nguyễn Thanh E"
            full_name = "Nguyễn Thanh E"
            citizen_id = "567890123456"
            ownership_percentage = 60
            control_method = "EQUITY"
        },
        @{
            name = "Trần Hồng F"
            full_name = "Trần Hồng F"
            citizen_id = "678901234567"
            ownership_percentage = 40
            control_method = "EQUITY"
        }
    )
} | ConvertTo-Json -Depth 10

Test-Endpoint `
    -Name "UC-01: Registration with Beneficial Owners" `
    -Method "POST" `
    -Endpoint "/api/v1/business/registration/register" `
    -Body $beneficialOwnerRegistration `
    -ExpectedStatus 201

# ============================================================================
# TEST 4: UC-02 Amendment - Valid Amendment
# ============================================================================
Write-Host "TEST 4: Valid Amendment" -ForegroundColor Magenta
Write-Host "Purpose: Amendment request should pass policy validation" -ForegroundColor Gray
Write-Host ""

$validAmendment = @{
    registration_id = "REG-20250126-ABC12345"
    amendment_type = "GENERAL_INFO"
    change_date = (Get-Date).ToString("yyyy-MM-dd")
    changes = @{
        enterprise_name = "Công Ty TNHH Phát Triển Phần Mềm Mới"
        address = "456 Đường Lê Lợi, Quận 1, TP HCM"
    }
    submitted_by = "123456789012"
    submission_method = "PAPER"
} | ConvertTo-Json -Depth 10

Test-Endpoint `
    -Name "UC-02: Amendment (Name & Address)" `
    -Method "POST" `
    -Endpoint "/api/v1/business/amendment/submit" `
    -Body $validAmendment `
    -ExpectedStatus 201

# ============================================================================
# TEST 5: UC-02 Amendment - Owner Change
# ============================================================================
Write-Host "TEST 5: Amendment with Owner Change" -ForegroundColor Magenta
Write-Host "Purpose: Owner change amendment with policy validation" -ForegroundColor Gray
Write-Host ""

$ownerAmendment = @{
    registration_id = "REG-20250126-XYZ78910"
    amendment_type = "OWNER_CHANGE"
    change_date = (Get-Date).ToString("yyyy-MM-dd")
    changes = @{
        beneficial_owners = @("Updated ownership structure")
    }
    submitted_by = "345678901234"
    submission_method = "PAPER"
    beneficial_owners_updated = @(
        @{
            name = "Vũ Thị G"
            full_name = "Vũ Thị G"
            citizen_id = "789012345678"
            ownership_percentage = 35
            control_method = "EQUITY"
        },
        @{
            name = "Hoàng Văn H"
            full_name = "Hoàng Văn H"
            citizen_id = "890123456789"
            ownership_percentage = 30
            control_method = "VOTING_RIGHTS"
        },
        @{
            name = "Phan Thị I"
            full_name = "Phan Thị I"
            citizen_id = "901234567890"
            ownership_percentage = 35
            control_method = "EQUITY"
        }
    )
} | ConvertTo-Json -Depth 10

Test-Endpoint `
    -Name "UC-02: Amendment with Owner Change" `
    -Method "POST" `
    -Endpoint "/api/v1/business/amendment/submit" `
    -Body $ownerAmendment `
    -ExpectedStatus 201

# ============================================================================
# TEST 6: Policy Service Health
# ============================================================================
Write-Host "TEST 6: Policy Service Health Check" -ForegroundColor Magenta
Write-Host "Purpose: Verify policy service is accessible" -ForegroundColor Gray
Write-Host ""

try {
    Write-Host "Checking policy service health..." -ForegroundColor Yellow
    $healthResponse = Invoke-WebRequest `
        -Uri "$POLICY_BASE_URL/health" `
        -Method GET `
        -ErrorAction Stop `
        -SkipHttpErrorCheck

    if ($healthResponse.StatusCode -eq 200) {
        Write-Host "✓ Policy Service Healthy" -ForegroundColor Green
        $TEST_RESULTS += [PSCustomObject]@{
            Name = "Policy Service: Health"
            Status = "PASS"
            Details = "Service is running"
            Duration = 0
        }
    } else {
        Write-Host "✗ Policy Service Health Check Failed: $($healthResponse.StatusCode)" -ForegroundColor Red
        $TEST_RESULTS += [PSCustomObject]@{
            Name = "Policy Service: Health"
            Status = "FAIL"
            Details = "Status $($healthResponse.StatusCode)"
            Duration = 0
        }
    }
} catch {
    Write-Host "✗ Error checking policy service: $($_.Exception.Message)" -ForegroundColor Red
    $TEST_RESULTS += [PSCustomObject]@{
        Name = "Policy Service: Health"
        Status = "ERROR"
        Details = $_.Exception.Message
        Duration = 0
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
Write-Host "Passed: $passCount (${passPercentage}%)" -ForegroundColor Green
Write-Host "Failed: $failCount" -ForegroundColor Red
Write-Host "Errors: $errorCount" -ForegroundColor Yellow
Write-Host ""

Write-Host "Test Results:" -ForegroundColor White
$TEST_RESULTS | Format-Table -AutoSize -Property Name, Status | Out-String | Write-Host

# Save results to file
$timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
$resultFile = "phase9_test_results_v2_$timestamp.json"
$TEST_RESULTS | ConvertTo-Json | Out-File -FilePath $resultFile -Encoding UTF8
Write-Host "Results saved to: $resultFile" -ForegroundColor Gray

Write-Host ""
if ($failCount -eq 0 -and $errorCount -eq 0) {
    Write-Host "✓ ALL TESTS PASSED - Phase 9 Integration Complete" -ForegroundColor Green
} else {
    Write-Host "⚠ SOME TESTS FAILED - Review details above" -ForegroundColor Yellow
}

Write-Host ""
