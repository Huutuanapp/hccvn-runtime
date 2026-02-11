#!/usr/bin/env pwsh
# Phase 8: Policy Service Integration Test

param(
    [string]$PolicyUrl = "http://127.0.0.1:18091"
)

Write-Host "=== Phase 8: Policy Service Integration Testing ==="
Write-Host "Policy Service: $PolicyUrl"
Write-Host ""

# Test 1: Get Rules Summary
Write-Host "[TEST-01] Get Business Rules Summary"
try {
    $rules = Invoke-WebRequest -Uri "$PolicyUrl/api/v1/business/rules/summary" -ErrorAction Stop | 
        Select-Object -ExpandProperty Content | ConvertFrom-Json
    Write-Host "  Policy Version: $($rules.policy_version)"
    Write-Host "  Decree: $($rules.decree_reference)"
    Write-Host "  Validation Codes: $($rules.validation_codes.Count)"
    Write-Host "  [ OK ] Rules summary retrieved"
} catch {
    Write-Host "  [FAIL] $($_.Exception.Message)"
}

# Test 2: Validate Valid Registration
Write-Host "`n[TEST-02] Validate Valid Registration Request"
$validPayload = @{
    enterprise_name = "Valid Enterprise Ltd"
    enterprise_type = "COMPANY_LIMITED_LIABILITY"
    registered_address = "123 Valid Street, Ho Chi Minh City"
    responsible_person_citizen_id = "079123456789"
    submission_method = "PAPER"
    business_line_level_4_validated = $true
    beneficial_owners = @(
        @{ name = "Owner 1"; citizen_id = "079111111111"; ownership_percent = 60 }
        @{ name = "Owner 2"; citizen_id = "079222222222"; ownership_percent = 40 }
    )
    business_lines = @("Manufacturing", "Trading")
} | ConvertTo-Json -Depth 10

try {
    $response = Invoke-WebRequest -Uri "$PolicyUrl/api/v1/business/validate/registration" `
        -Method POST `
        -ContentType "application/json" `
        -Body $validPayload `
        -ErrorAction Stop | 
        Select-Object -ExpandProperty Content | ConvertFrom-Json
    
    Write-Host "  Is Valid: $($response.is_valid)"
    Write-Host "  Compliance Score: $($response.compliance_score)"
    Write-Host "  Issues Count: $($response.issues.Count)"
    
    if ($response.issues.Count -gt 0) {
        Write-Host "  Issues:"
        $response.issues | ForEach-Object {
            Write-Host "    - [$($_.severity)] $($_.code): $($_.message)"
        }
    }
    
    Write-Host "  [ OK ] Validation completed"
} catch {
    Write-Host "  [FAIL] $($_.Exception.Message)"
}

# Test 3: Validate Invalid Registration (Missing Business Lines)
Write-Host "`n[TEST-03] Validate Invalid Registration (Not Business Line Validated)"
$invalidPayload = @{
    enterprise_name = "Invalid Enterprise"
    enterprise_type = "COMPANY_LIMITED_LIABILITY"
    registered_address = "456 Invalid St"
    responsible_person_citizen_id = "079987654321"
    submission_method = "PAPER"
    business_line_level_4_validated = $false
} | ConvertTo-Json -Depth 10

try {
    $response = Invoke-WebRequest -Uri "$PolicyUrl/api/v1/business/validate/registration" `
        -Method POST `
        -ContentType "application/json" `
        -Body $invalidPayload `
        -ErrorAction Stop | 
        Select-Object -ExpandProperty Content | ConvertFrom-Json
    
    Write-Host "  Is Valid: $($response.is_valid)"
    Write-Host "  Compliance Score: $($response.compliance_score)"
    Write-Host "  Issues Count: $($response.issues.Count)"
    
    $errorCount = ($response.issues | Where-Object { $_.severity -eq "ERROR" }).Count
    Write-Host "  ERROR Issues: $errorCount"
    
    if ($response.issues.Count -gt 0) {
        Write-Host "  Issues:"
        $response.issues | ForEach-Object {
            Write-Host "    - [$($_.severity)] $($_.code): $($_.message)"
        }
    }
    
    if (-not $response.is_valid) {
        Write-Host "  [ OK ] Invalid request correctly rejected"
    } else {
        Write-Host "  [FAIL] Invalid request not detected"
    }
} catch {
    Write-Host "  [FAIL] $($_.Exception.Message)"
}

# Test 4: Validate Online Submission Without E-Signature
Write-Host "`n[TEST-04] Validate Online Submission (Missing E-Signature)"
$onlinePayload = @{
    enterprise_name = "Online Enterprise"
    enterprise_type = "COMPANY_LIMITED_LIABILITY"
    registered_address = "789 Online Boulevard"
    responsible_person_citizen_id = "079555555555"
    submission_method = "ONLINE"
    business_line_level_4_validated = $true
} | ConvertTo-Json -Depth 10

try {
    $response = Invoke-WebRequest -Uri "$PolicyUrl/api/v1/business/validate/registration" `
        -Method POST `
        -ContentType "application/json" `
        -Body $onlinePayload `
        -ErrorAction Stop | 
        Select-Object -ExpandProperty Content | ConvertFrom-Json
    
    Write-Host "  Is Valid: $($response.is_valid)"
    Write-Host "  Compliance Score: $($response.compliance_score)"
    
    $val025 = $response.issues | Where-Object { $_.code -eq "VAL-025" }
    if ($val025) {
        Write-Host "  VAL-025 Triggered: $($val025.message)"
        Write-Host "  Severity: $($val025.severity)"
        Write-Host "  [ OK ] E-signature validation working"
    }
} catch {
    Write-Host "  [FAIL] $($_.Exception.Message)"
}

# Test 5: Validate Amendment
Write-Host "`n[TEST-05] Validate Amendment Request"
$amendPayload = @{
    registration_id = "REG-20260126-AAAABBBB"
    amendment_type = "GENERAL_INFO"
    changes = @{
        enterprise_name = "Updated Name Ltd"
    }
    submission_method = "PAPER"
} | ConvertTo-Json -Depth 10

try {
    $response = Invoke-WebRequest -Uri "$PolicyUrl/api/v1/business/validate/amendment" `
        -Method POST `
        -ContentType "application/json" `
        -Body $amendPayload `
        -ErrorAction Stop | 
        Select-Object -ExpandProperty Content | ConvertFrom-Json
    
    Write-Host "  Is Valid: $($response.is_valid)"
    Write-Host "  Compliance Score: $($response.compliance_score)"
    Write-Host "  Issues Count: $($response.issues.Count)"
    
    if ($response.is_valid) {
        Write-Host "  [ OK ] Valid amendment accepted"
    }
} catch {
    Write-Host "  [FAIL] $($_.Exception.Message)"
}

# Test 6: Validate Prohibited Enterprise Name
Write-Host "`n[TEST-06] Validate Prohibited Enterprise Name"
$prohibitedPayload = @{
    enterprise_name = "COMMUNIST PARTY TRADING CO"
    enterprise_type = "COMPANY_LIMITED_LIABILITY"
    registered_address = "123 Prohibited St"
    responsible_person_citizen_id = "079888888888"
    submission_method = "PAPER"
    business_line_level_4_validated = $true
} | ConvertTo-Json -Depth 10

try {
    $response = Invoke-WebRequest -Uri "$PolicyUrl/api/v1/business/validate/registration" `
        -Method POST `
        -ContentType "application/json" `
        -Body $prohibitedPayload `
        -ErrorAction Stop | 
        Select-Object -ExpandProperty Content | ConvertFrom-Json
    
    Write-Host "  Is Valid: $($response.is_valid)"
    
    $val028 = $response.issues | Where-Object { $_.code -eq "VAL-028" }
    if ($val028) {
        Write-Host "  VAL-028 Triggered: $($val028.message)"
        Write-Host "  [ OK ] Prohibited name detected"
    } else {
        Write-Host "  [FAIL] Prohibited name not detected"
    }
} catch {
    Write-Host "  [FAIL] $($_.Exception.Message)"
}

Write-Host "`n=== Phase 8 Policy Testing Complete ==="
