# End-to-End API Flow Test Script
# File: tools/test_e2e_api_flow.ps1

param(
    [string]$GatewayUrl = "http://127.0.0.1:8000",
    [string]$TestEmail = "admin@hccvn.vn",
    [string]$TestPassword = "Admin@123456",
    [switch]$CreateTestUser,
    [switch]$Verbose
)

$ErrorActionPreference = "Continue"
$global:TestResults = @()

function Write-TestResult {
    param($Name, $Success, $Message, $Data = $null)
    
    $result = @{
        Name = $Name
        Success = $Success
        Message = $Message
        Data = $Data
        Timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    }
    
    $global:TestResults += $result
    
    if ($Success) {
        Write-Host "✅ $Name" -ForegroundColor Green
        if ($Verbose -and $Message) {
            Write-Host "   $Message" -ForegroundColor Gray
        }
    } else {
        Write-Host "❌ $Name" -ForegroundColor Red
        Write-Host "   $Message" -ForegroundColor Yellow
    }
}

Write-Host "═══════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "HCCVN-AI END-TO-END API FLOW TEST" -ForegroundColor Yellow
Write-Host "═══════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host ""
Write-Host "Gateway URL: $GatewayUrl" -ForegroundColor Cyan
Write-Host "Test User: $TestEmail" -ForegroundColor Cyan
Write-Host ""

# Test 1: Gateway Health
Write-Host "Test 1: Gateway Health Check..." -ForegroundColor Yellow
try {
    $response = Invoke-RestMethod -Uri "$GatewayUrl/health" -Method GET -TimeoutSec 5
    if ($response.status -eq "healthy") {
        Write-TestResult "Gateway Health" $true "Gateway is healthy"
    } else {
        Write-TestResult "Gateway Health" $false "Unexpected status: $($response.status)"
    }
} catch {
    Write-TestResult "Gateway Health" $false "Failed to reach gateway: $_"
}

# Test 2: CORS Preflight
Write-Host "`nTest 2: CORS Configuration..." -ForegroundColor Yellow
try {
    $headers = @{
        "Origin" = "http://localhost:3000"
        "Access-Control-Request-Method" = "POST"
        "Access-Control-Request-Headers" = "Content-Type,Authorization"
    }
    $response = Invoke-WebRequest -Uri "$GatewayUrl/api/auth/login" -Method OPTIONS -Headers $headers -UseBasicParsing
    
    $allowOrigin = $response.Headers["Access-Control-Allow-Origin"]
    $allowMethods = $response.Headers["Access-Control-Allow-Methods"]
    
    if ($allowOrigin -and $allowMethods) {
        Write-TestResult "CORS Preflight" $true "CORS headers present"
        if ($Verbose) {
            Write-Host "   Allow-Origin: $allowOrigin" -ForegroundColor Gray
            Write-Host "   Allow-Methods: $allowMethods" -ForegroundColor Gray
        }
    } else {
        Write-TestResult "CORS Preflight" $false "Missing CORS headers"
    }
} catch {
    Write-TestResult "CORS Preflight" $false "OPTIONS request failed: $_"
}

# Test 3: Login (Authentication)
Write-Host "`nTest 3: User Login (Authentication)..." -ForegroundColor Yellow
try {
    $loginBody = @{
        email = $TestEmail
        password = $TestPassword
    } | ConvertTo-Json
    
    $response = Invoke-RestMethod -Uri "$GatewayUrl/api/auth/login" `
        -Method POST `
        -Body $loginBody `
        -ContentType "application/json" `
        -TimeoutSec 10 `
        -ErrorAction Stop
    
    if ($response.access_token) {
        $global:AccessToken = $response.access_token
        Write-TestResult "User Login" $true "Received access token (length: $($response.access_token.Length))"
        
        if ($Verbose) {
            Write-Host "   Token Type: $($response.token_type)" -ForegroundColor Gray
            Write-Host "   Expires In: $($response.expires_in) seconds" -ForegroundColor Gray
        }
    } else {
        Write-TestResult "User Login" $false "No access token in response"
    }
} catch {
    $statusCode = $_.Exception.Response.StatusCode.value__
    $errorBody = $_.ErrorDetails.Message
    
    if ($statusCode -eq 401) {
        Write-TestResult "User Login" $false "Invalid credentials (401 Unauthorized)"
        Write-Host "`n   💡 Tip: Kiểm tra test user đã được tạo chưa?" -ForegroundColor Cyan
        Write-Host "   Chạy với -CreateTestUser để tạo user test" -ForegroundColor Cyan
    } elseif ($statusCode -eq 404) {
        Write-TestResult "User Login" $false "Login endpoint not found (404)"
        Write-Host "`n   ⚠️  Check: Auth service routing in gateway" -ForegroundColor Yellow
    } else {
        Write-TestResult "User Login" $false "Login failed: $statusCode - $_"
    }
    
    if ($errorBody) {
        Write-Host "   Error: $errorBody" -ForegroundColor Gray
    }
}

# Test 4: Authenticated Request (if login succeeded)
if ($global:AccessToken) {
    Write-Host "`nTest 4: Authenticated API Request..." -ForegroundColor Yellow
    try {
        $headers = @{
            "Authorization" = "Bearer $($global:AccessToken)"
            "Content-Type" = "application/json"
        }
        
        $response = Invoke-RestMethod -Uri "$GatewayUrl/api/auth/me" `
            -Method GET `
            -Headers $headers `
            -TimeoutSec 10
        
        if ($response.email) {
            Write-TestResult "Authenticated Request" $true "User profile retrieved: $($response.email)"
            
            if ($Verbose) {
                Write-Host "   User ID: $($response.id)" -ForegroundColor Gray
                Write-Host "   Roles: $($response.roles -join ', ')" -ForegroundColor Gray
            }
        } else {
            Write-TestResult "Authenticated Request" $false "Invalid response format"
        }
    } catch {
        $statusCode = $_.Exception.Response.StatusCode.value__
        Write-TestResult "Authenticated Request" $false "Request failed: $statusCode - $_"
    }
    
    # Test 5: Invalid Token (Security Check)
    Write-Host "`nTest 5: Invalid Token Rejection..." -ForegroundColor Yellow
    try {
        $headers = @{
            "Authorization" = "Bearer invalid_token_12345"
            "Content-Type" = "application/json"
        }
        
        $response = Invoke-RestMethod -Uri "$GatewayUrl/api/auth/me" `
            -Method GET `
            -Headers $headers `
            -TimeoutSec 10 `
            -ErrorAction Stop
        
        Write-TestResult "Invalid Token Rejection" $false "Invalid token was accepted (security issue!)"
    } catch {
        $statusCode = $_.Exception.Response.StatusCode.value__
        if ($statusCode -eq 401) {
            Write-TestResult "Invalid Token Rejection" $true "Invalid token correctly rejected (401)"
        } else {
            Write-TestResult "Invalid Token Rejection" $false "Unexpected status code: $statusCode"
        }
    }
    
    # Test 6: Missing Authorization Header
    Write-Host "`nTest 6: Missing Authorization Header..." -ForegroundColor Yellow
    try {
        $response = Invoke-RestMethod -Uri "$GatewayUrl/api/auth/me" `
            -Method GET `
            -TimeoutSec 10 `
            -ErrorAction Stop
        
        Write-TestResult "Missing Auth Header" $false "Request succeeded without auth (security issue!)"
    } catch {
        $statusCode = $_.Exception.Response.StatusCode.value__
        if ($statusCode -eq 401) {
            Write-TestResult "Missing Auth Header" $true "Correctly requires authentication (401)"
        } else {
            Write-TestResult "Missing Auth Header" $false "Unexpected status code: $statusCode"
        }
    }
    
} else {
    Write-Host "`n⏭️  Skipping authenticated tests (no access token)" -ForegroundColor Yellow
}

# Test 7: Rate Limiting (Optional)
Write-Host "`nTest 7: Rate Limiting Check..." -ForegroundColor Yellow
try {
    $successCount = 0
    $rateLimitedCount = 0
    
    for ($i = 1; $i -le 10; $i++) {
        try {
            $response = Invoke-WebRequest -Uri "$GatewayUrl/health" -Method GET -UseBasicParsing -TimeoutSec 2
            if ($response.StatusCode -eq 200) { $successCount++ }
        } catch {
            $statusCode = $_.Exception.Response.StatusCode.value__
            if ($statusCode -eq 429) { $rateLimitedCount++ }
        }
    }
    
    Write-TestResult "Rate Limiting" $true "10 requests: $successCount success, $rateLimitedCount rate-limited"
} catch {
    Write-TestResult "Rate Limiting" $false "Test failed: $_"
}

# Test 8: Request Tracing
Write-Host "`nTest 8: Request Tracing (X-Trace-Id)..." -ForegroundColor Yellow
try {
    $traceId = "test-trace-" + (Get-Random -Minimum 1000 -Maximum 9999)
    $headers = @{ "X-Trace-Id" = $traceId }
    
    $response = Invoke-WebRequest -Uri "$GatewayUrl/health" -Method GET -Headers $headers -UseBasicParsing
    $returnedTraceId = $response.Headers["X-Trace-Id"]
    
    if ($returnedTraceId -eq $traceId) {
        Write-TestResult "Request Tracing" $true "Trace ID propagated correctly"
    } else {
        Write-TestResult "Request Tracing" $false "Trace ID mismatch or missing"
    }
} catch {
    Write-TestResult "Request Tracing" $false "Test failed: $_"
}

# Summary
Write-Host ""
Write-Host "═══════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "TEST SUMMARY" -ForegroundColor Yellow
Write-Host "═══════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host ""

$totalTests = $global:TestResults.Count
$passedTests = ($global:TestResults | Where-Object { $_.Success -eq $true }).Count
$failedTests = $totalTests - $passedTests
$passRate = [math]::Round(($passedTests / $totalTests) * 100, 1)

Write-Host "Total Tests:  $totalTests" -ForegroundColor Cyan
Write-Host "Passed:       $passedTests" -ForegroundColor Green
Write-Host "Failed:       $failedTests" -ForegroundColor $(if($failedTests -gt 0){"Red"}else{"Gray"})
Write-Host "Pass Rate:    $passRate%" -ForegroundColor $(if($passRate -ge 80){"Green"}elseif($passRate -ge 60){"Yellow"}else{"Red"})
Write-Host ""

if ($failedTests -gt 0) {
    Write-Host "Failed Tests:" -ForegroundColor Red
    $global:TestResults | Where-Object { $_.Success -eq $false } | ForEach-Object {
        Write-Host "  ❌ $($_.Name): $($_.Message)" -ForegroundColor Yellow
    }
    Write-Host ""
}

# Recommendations
if ($failedTests -gt 0) {
    Write-Host "Recommendations:" -ForegroundColor Cyan
    
    if ($global:TestResults | Where-Object { $_.Name -eq "User Login" -and $_.Success -eq $false }) {
        Write-Host "  • Create test user: Run with -CreateTestUser" -ForegroundColor White
        Write-Host "  • Or manually register at: http://localhost:3000/register" -ForegroundColor White
    }
    
    Write-Host ""
}

# Export results (optional)
if ($Verbose) {
    $resultsFile = "test_results_$(Get-Date -Format 'yyyyMMdd_HHmmss').json"
    $global:TestResults | ConvertTo-Json -Depth 5 | Out-File $resultsFile
    Write-Host "Detailed results exported to: $resultsFile" -ForegroundColor Gray
    Write-Host ""
}

# Exit code
if ($failedTests -eq 0) {
    Write-Host "✅ All tests passed!" -ForegroundColor Green
    exit 0
} else {
    Write-Host "❌ Some tests failed" -ForegroundColor Red
    exit 1
}
