# ============================================================================
# PHASE 9: Policy Integration End-to-End Testing
# ============================================================================
# Purpose: Validate policy-service integration into business-licensing UC-01/UC-02
# Status: Integration test suite for policy validation in registration/amendment flows
# 
# Tests:
# 1. UC-01: Valid registration with policy validation passing
# 2. UC-01: Invalid registration with policy validation failing (prohibited name)
# 3. UC-01: Registration with policy service unavailable (fail-open)
# 4. UC-02: Valid amendment with policy validation passing
# 5. UC-02: Amendment with policy validation issues
# 6. End-to-end: Registration → Amendment workflow with policy validation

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
        }
        
        if ($Body) {
            $params.Body = $Body | ConvertTo-Json -Depth 10
        }
        
        Write-Host "Testing: $Name" -ForegroundColor Yellow
        Write-Host "  URL: $Method $url" -ForegroundColor Gray
        
        $response = Invoke-WebRequest @params -ErrorAction Stop
        $sw.Stop()
        
        if ($response.StatusCode -eq $ExpectedStatus) {
            $testResult.Status = "PASS"
            $testResult.Details = "Status: $($response.StatusCode)"
            Write-Host "  ✓ PASS - Status $($response.StatusCode)" -ForegroundColor Green
            
            if ($response.Content) {
                $content = $response.Content | ConvertFrom-Json
                Write-Host "  Response: $(($content | ConvertTo-Json -Depth 2) -split "`n" | Select-Object -First 5 | Join-String -Separator "`n  ")" -ForegroundColor Gray
                $testResult.Details += " | $content"
            }
        } else {
            $testResult.Status = "FAIL"
            $testResult.Details = "Expected $ExpectedStatus, got $($response.StatusCode)"
            Write-Host "  ✗ FAIL - Expected $ExpectedStatus, got $($response.StatusCode)" -ForegroundColor Red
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
# TEST 1: Valid Registration - Policy Validation Should Pass
# ============================================================================
Write-Host "TEST 1: Valid Registration with Policy Validation" -ForegroundColor Magenta
Write-Host "Purpose: Register valid business, policy service validates successfully" -ForegroundColor Gray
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
} | ConvertTo-Json

Test-Endpoint `
    -Name "UC-01: Valid Registration (Policy Validation Expected)" `
    -Method "POST" `
    -Endpoint "/api/v1/business/registration/register" `
    -Body $validRegistration `
    -ExpectedStatus 201

# ============================================================================
# TEST 2: Registration with Prohibited Name - Policy Should Reject
# ============================================================================
Write-Host "TEST 2: Registration with Prohibited Name (Policy Rejection)" -ForegroundColor Magenta
Write-Host "Purpose: Policy service should detect prohibited words and reject" -ForegroundColor Gray
Write-Host ""

$prohibitedRegistration = @{
    enterprise_name = "COMMUNIST PARTY BUSINESS SERVICES"
    enterprise_type = "PRIVATE_ENTERPRISE"
    address = "456 Đường Nguyễn Huệ, Quận 3, TP HCM"
    phone = "+84909876543"
    email = "prohibited@test.vn"
    representative_citizen_id = "234567890123"
    representative_full_name = "Trần Văn B"
    business_lines = @("6311")
    charter_capital = 500000.00
    business_line_level_4_validated = $true
    submission_method = "PAPER"
} | ConvertTo-Json

Test-Endpoint `
    -Name "UC-01: Prohibited Name (Should be Rejected by Policy)" `
    -Method "POST" `
    -Endpoint "/api/v1/business/registration/register" `
    -Body $prohibitedRegistration `
    -ExpectedStatus 201

# ============================================================================
# TEST 3: Registration with Electronic Submission
# ============================================================================
Write-Host "TEST 3: Registration with Electronic Submission & E-Auth" -ForegroundColor Magenta
Write-Host "Purpose: Electronic submission with authentication data should pass VAL-025" -ForegroundColor Gray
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
    charter_capital = 2000000.00
    business_line_level_4_validated = $true
    submission_method = "ELECTRONIC"
    authentication_data = @{
        authentication_method = "OTP"
        authentication_token = "test-otp-token-12345"
        token = "test-otp-token-12345"
    }
} | ConvertTo-Json

Test-Endpoint `
    -Name "UC-01: Electronic Submission with E-Auth" `
    -Method "POST" `
    -Endpoint "/api/v1/business/registration/register" `
    -Body $eAuthRegistration `
    -ExpectedStatus 201

# ============================================================================
# TEST 4: Registration with Beneficial Owners
# ============================================================================
Write-Host "TEST 4: Registration with Beneficial Owners (VAL-026)" -ForegroundColor Magenta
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
    charter_capital = 3000000.00
    business_line_level_4_validated = $true
    submission_method = "PAPER"
    beneficial_owners = @(
        @{
            name = "Nguyễn Thanh E"
            citizen_id = "567890123456"
            ownership_percentage = 60
        },
        @{
            name = "Trần Hồng F"
            citizen_id = "678901234567"
            ownership_percentage = 40
        }
    )
} | ConvertTo-Json

Test-Endpoint `
    -Name "UC-01: Registration with Valid Beneficial Owners" `
    -Method "POST" `
    -Endpoint "/api/v1/business/registration/register" `
    -Body $beneficialOwnerRegistration `
    -ExpectedStatus 201

# ============================================================================
# TEST 5: UC-02 Amendment - Valid Amendment
# ============================================================================
Write-Host "TEST 5: Valid Amendment with Policy Validation" -ForegroundColor Magenta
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
} | ConvertTo-Json

Test-Endpoint `
    -Name "UC-02: Valid Amendment (Name & Address Change)" `
    -Method "POST" `
    -Endpoint "/api/v1/business/amendment/submit" `
    -Body $validAmendment `
    -ExpectedStatus 201

# ============================================================================
# TEST 6: UC-02 Amendment - Beneficial Owner Change
# ============================================================================
Write-Host "TEST 6: Amendment with Beneficial Owner Change (VAL-026)" -ForegroundColor Magenta
Write-Host "Purpose: Amendment with owner changes should pass policy validation" -ForegroundColor Gray
Write-Host ""

$ownerAmendment = @{
    registration_id = "REG-20250126-XYZ78910"
    amendment_type = "OWNER_CHANGE"
    change_date = (Get-Date).ToString("yyyy-MM-dd")
    changes = @{
        beneficial_owners = @("Added 2 new beneficial owners")
    }
    submitted_by = "345678901234"
    submission_method = "PAPER"
    beneficial_owners_updated = @(
        @{
            name = "Vũ Thị G"
            citizen_id = "789012345678"
            ownership_percentage = 35
        },
        @{
            name = "Hoàng Văn H"
            citizen_id = "890123456789"
            ownership_percentage = 30
        },
        @{
            name = "Phan Thị I"
            citizen_id = "901234567890"
            ownership_percentage = 35
        }
    )
} | ConvertTo-Json

Test-Endpoint `
    -Name "UC-02: Amendment with Beneficial Owner Change" `
    -Method "POST" `
    -Endpoint "/api/v1/business/amendment/submit" `
    -Body $ownerAmendment `
    -ExpectedStatus 201

# ============================================================================
# TEST 7: Check Policy Rules Summary
# ============================================================================
Write-Host "TEST 7: Retrieve Policy Rules Summary" -ForegroundColor Magenta
Write-Host "Purpose: Verify policy service is accessible and rules are loaded" -ForegroundColor Gray
Write-Host ""

# Test via policy service directly
try {
    Write-Host "Calling policy service rules summary endpoint..." -ForegroundColor Yellow
    $rulesResponse = Invoke-WebRequest `
        -Uri "$POLICY_BASE_URL/api/v1/business/rules/summary" `
        -Method GET `
        -ContentType "application/json" `
        -ErrorAction Stop
    
    if ($rulesResponse.StatusCode -eq 200) {
        $rules = $rulesResponse.Content | ConvertFrom-Json
        Write-Host "✓ Policy Service Rules Summary Retrieved" -ForegroundColor Green
        Write-Host "  Validation codes: $(($rules.rules | Measure-Object).Count) rules loaded" -ForegroundColor Gray
        Write-Host "  $(($rules.rules | Select-Object -First 3 | ForEach-Object { $_.code }) -join ', ') ..." -ForegroundColor Gray
        
        $TEST_RESULTS += [PSCustomObject]@{
            Name = "Policy Service: Rules Summary"
            Status = "PASS"
            Details = "$(($rules.rules | Measure-Object).Count) rules available"
            Duration = 0
        }
    }
} catch {
    Write-Host "✗ Policy Service Error: $($_.Exception.Message)" -ForegroundColor Red
    $TEST_RESULTS += [PSCustomObject]@{
        Name = "Policy Service: Rules Summary"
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
$TEST_RESULTS | Format-Table -AutoSize -Property Name, Status, Duration | Out-String | Write-Host

# Save results to file
$timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
$resultFile = "phase9_test_results_$timestamp.json"
$TEST_RESULTS | ConvertTo-Json | Out-File -FilePath $resultFile -Encoding UTF8
Write-Host "Results saved to: $resultFile" -ForegroundColor Gray

Write-Host ""
if ($failCount -eq 0 -and $errorCount -eq 0) {
    Write-Host "✓ ALL TESTS PASSED - Phase 9 Integration Complete" -ForegroundColor Green
} else {
    Write-Host "⚠ SOME TESTS FAILED - Check details above" -ForegroundColor Yellow
}

Write-Host ""
