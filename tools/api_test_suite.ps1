# =============================================================================
# 📄 Path: tools/api_test_suite.ps1
# EN: Comprehensive API testing suite for all microservices
# VI: Bộ test API toàn diện cho tất cả microservices
# =============================================================================

param(
    [string]$AdminEmail = "admin@hccvn.local",
    [string]$AdminPassword = "admin123",
    [switch]$Verbose
)

$Global:TestResults = @()
$Global:AccessToken = $null

function Write-TestHeader {
    param($Title)
    Write-Host ""
    Write-Host "╔════════════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
    Write-Host "║  $($Title.PadRight(60)) ║" -ForegroundColor Cyan
    Write-Host "╚════════════════════════════════════════════════════════════════╝" -ForegroundColor Cyan
    Write-Host ""
}

function Write-TestStep {
    param($Step, $Description)
    Write-Host "[$Step] $Description" -ForegroundColor Yellow
}

function Write-TestResult {
    param($TestName, $Success, $Details = "")
    
    $status = if ($Success) { "✅ PASS" } else { "❌ FAIL" }
    $color = if ($Success) { "Green" } else { "Red" }
    
    Write-Host "  $status - $TestName" -ForegroundColor $color
    
    if ($Details -and $Verbose) {
        Write-Host "    └─ $Details" -ForegroundColor Gray
    }
    
    $Global:TestResults += @{
        TestName = $TestName
        Success = $Success
        Details = $Details
        Timestamp = Get-Date
    }
}

function Test-ApiEndpoint {
    param(
        $Method = "GET",
        $Url,
        $Body = $null,
        $Headers = @{},
        $ExpectedStatus = 200
    )
    
    try {
        $params = @{
            Method = $Method
            Uri = $Url
            Headers = $Headers
            ContentType = "application/json"
            TimeoutSec = 10
        }
        
        if ($Body) {
            $params.Body = ($Body | ConvertTo-Json -Depth 10)
        }
        
        $response = Invoke-RestMethod @params -ErrorAction Stop
        
        return @{
            Success = $true
            StatusCode = 200
            Data = $response
        }
    }
    catch {
        $statusCode = 0
        if ($_.Exception.Response) {
            $statusCode = [int]$_.Exception.Response.StatusCode
        }
        
        return @{
            Success = ($statusCode -eq $ExpectedStatus)
            StatusCode = $statusCode
            Error = $_.Exception.Message
        }
    }
}

# =============================================================================
# Test Suite 1: Authentication Service
# =============================================================================
function Test-AuthService {
    Write-TestHeader "🔐 Authentication Service Tests"
    
    # Test 1: Login
    Write-TestStep "1" "Login with admin credentials"
    
    # Auth service uses OAuth2 form data, not JSON
    try {
        $body = "username=$AdminEmail&password=$AdminPassword"
        $response = Invoke-RestMethod `
            -Method POST `
            -Uri "http://localhost:8080/api/auth/login" `
            -Body $body `
            -ContentType "application/x-www-form-urlencoded" `
            -ErrorAction Stop
        
        $loginResult = @{
            Success = $true
            Data = $response
        }
    }
    catch {
        $loginResult = @{
            Success = $false
            Error = $_.Exception.Message
        }
    }
    
    if ($loginResult.Success -and $loginResult.Data.access_token) {
        $Global:AccessToken = $loginResult.Data.access_token
        Write-TestResult "Admin Login" $true "Token acquired"
    } else {
        Write-TestResult "Admin Login" $false $loginResult.Error
        return
    }
    
    # Test 2: Get Current User
    Write-TestStep "2" "Get current user profile (/me)"
    $meResult = Test-ApiEndpoint `
        -Method GET `
        -Url "http://localhost:8080/api/auth/me" `
        -Headers @{ Authorization = "Bearer $Global:AccessToken" }
    
    if ($meResult.Success -and $meResult.Data.email -eq $AdminEmail) {
        Write-TestResult "Get Current User" $true "Email: $($meResult.Data.email)"
    } else {
        Write-TestResult "Get Current User" $false $meResult.Error
    }
    
    # Test 3: JWKS Endpoint
    Write-TestStep "3" "Verify JWKS endpoint"
    $jwksResult = Test-ApiEndpoint `
        -Method GET `
        -Url "http://localhost:8080/api/auth/.well-known/jwks.json"
    
    if ($jwksResult.Success -and $jwksResult.Data.keys) {
        Write-TestResult "JWKS Endpoint" $true "Found $($jwksResult.Data.keys.Count) keys"
    } else {
        Write-TestResult "JWKS Endpoint" $false $jwksResult.Error
    }
    
    # Test 4: TOTP Status
    Write-TestStep "4" "Check TOTP MFA status"
    $totpResult = Test-ApiEndpoint `
        -Method GET `
        -Url "http://localhost:8080/api/auth/mfa/totp/status" `
        -Headers @{ Authorization = "Bearer $Global:AccessToken" }
    
    if ($totpResult.Success) {
        $enabled = $totpResult.Data.enabled
        Write-TestResult "TOTP Status Check" $true "MFA Enabled: $enabled"
    } else {
        Write-TestResult "TOTP Status Check" $false $totpResult.Error
    }
}

# =============================================================================
# Test Suite 2: User Service (RBAC)
# =============================================================================
function Test-UserService {
    Write-TestHeader "👥 User Service Tests"
    
    if (-not $Global:AccessToken) {
        Write-Host "❌ Skipping User Service tests - no access token" -ForegroundColor Red
        return
    }
    
    # Test 1: List Users
    Write-TestStep "1" "List all users"
    $usersResult = Test-ApiEndpoint `
        -Method GET `
        -Url "http://localhost:8080/api/v1/users?page=1&page_size=10" `
        -Headers @{ Authorization = "Bearer $Global:AccessToken" }
    
    if ($usersResult.Success -and $usersResult.Data.items) {
        Write-TestResult "List Users" $true "Found $($usersResult.Data.items.Count) users"
    } else {
        Write-TestResult "List Users" $false $usersResult.Error
    }
    
    # Test 2: List Roles
    Write-TestStep "2" "List all roles"
    $rolesResult = Test-ApiEndpoint `
        -Method GET `
        -Url "http://localhost:8080/api/v1/roles?skip=0&limit=10" `
        -Headers @{ Authorization = "Bearer $Global:AccessToken" }
    
    if ($rolesResult.Success -and $rolesResult.Data) {
        Write-TestResult "List Roles" $true "Found $(($rolesResult.Data | Measure-Object).Count) roles"
    } else {
        Write-TestResult "List Roles" $false $rolesResult.Error
    }
    
    # Test 3: Get Current User Permissions
    Write-TestStep "3" "Get current user permissions"
    $permsResult = Test-ApiEndpoint `
        -Method GET `
        -Url "http://localhost:8080/api/v1/permissions/me" `
        -Headers @{ Authorization = "Bearer $Global:AccessToken" }
    
    if ($permsResult.Success -and $permsResult.Data) {
        $permCount = ($permsResult.Data | Measure-Object).Count
        Write-TestResult "Get Permissions" $true "$permCount permissions"
    } else {
        Write-TestResult "Get Permissions" $false $permsResult.Error
    }
    
    # Test 4: Check Specific Permission
    Write-TestStep "4" "Check 'users.read' permission"
    $checkResult = Test-ApiEndpoint `
        -Method GET `
        -Url "http://localhost:8080/api/v1/permissions/me/check/users.read" `
        -Headers @{ Authorization = "Bearer $Global:AccessToken" }
    
    if ($checkResult.Success) {
        Write-TestResult "Check Permission" $true "has_permission: $($checkResult.Data.has_permission)"
    } else {
        Write-TestResult "Check Permission" $false $checkResult.Error
    }
}

# =============================================================================
# Test Suite 3: Data Service
# =============================================================================
function Test-DataService {
    Write-TestHeader "📊 Data Service Tests"
    
    if (-not $Global:AccessToken) {
        Write-Host "❌ Skipping Data Service tests - no access token" -ForegroundColor Red
        return
    }
    
    # Test 1: List Datasets
    Write-TestStep "1" "List all datasets"
    $datasetsResult = Test-ApiEndpoint `
        -Method GET `
        -Url "http://localhost:8080/api/data/datasets" `
        -Headers @{ Authorization = "Bearer $Global:AccessToken" }
    
    if ($datasetsResult.Success) {
        $count = if ($datasetsResult.Data -is [Array]) { $datasetsResult.Data.Count } else { 0 }
        Write-TestResult "List Datasets" $true "Found $count datasets"
    } else {
        Write-TestResult "List Datasets" $false $datasetsResult.Error
    }
    
    # Test 2: Create Dataset
    Write-TestStep "2" "Create test dataset"
    $testDataset = @{
        name = "Test Dataset $(Get-Date -Format 'HHmmss')"
        file_count = 10
        total_size_mb = 100.5
    }
    
    $createResult = Test-ApiEndpoint `
        -Method POST `
        -Url "http://localhost:8080/api/data/datasets" `
        -Headers @{ Authorization = "Bearer $Global:AccessToken" } `
        -Body $testDataset
    
    $datasetId = $null
    if ($createResult.Success -and $createResult.Data.id) {
        $datasetId = $createResult.Data.id
        Write-TestResult "Create Dataset" $true "ID: $datasetId"
    } else {
        Write-TestResult "Create Dataset" $false $createResult.Error
    }
    
    # Test 3: Update Dataset
    if ($datasetId) {
        Write-TestStep "3" "Update dataset"
        $updateResult = Test-ApiEndpoint `
            -Method PUT `
            -Url "http://localhost:8080/api/data/datasets/$datasetId" `
            -Headers @{ Authorization = "Bearer $Global:AccessToken" } `
            -Body @{
                name = "Updated Test Dataset"
                file_count = 15
                total_size_mb = 150.0
            }
        
        if ($updateResult.Success) {
            Write-TestResult "Update Dataset" $true "Name: $($updateResult.Data.name)"
        } else {
            Write-TestResult "Update Dataset" $false $updateResult.Error
        }
        
        # Test 4: Delete Dataset
        Write-TestStep "4" "Delete dataset"
        $deleteResult = Test-ApiEndpoint `
            -Method DELETE `
            -Url "http://localhost:8080/api/data/datasets/$datasetId" `
            -Headers @{ Authorization = "Bearer $Global:AccessToken" } `
            -ExpectedStatus 204
        
        if ($deleteResult.Success -or $deleteResult.StatusCode -eq 204) {
            Write-TestResult "Delete Dataset" $true "Deleted successfully"
        } else {
            Write-TestResult "Delete Dataset" $false $deleteResult.Error
        }
    } else {
        Write-TestStep "3-4" "Skipping update/delete tests - no dataset created"
    }
}

# =============================================================================
# Test Suite 4: Gateway Service
# =============================================================================
function Test-GatewayService {
    Write-TestHeader "🌐 Gateway Service Tests"
    
    # Test 1: Health Check
    Write-TestStep "1" "Gateway health check"
    $healthResult = Test-ApiEndpoint `
        -Method GET `
        -Url "http://localhost:8000/health"
    
    if ($healthResult.Success) {
        Write-TestResult "Gateway Health" $true $healthResult.Data.status
    } else {
        Write-TestResult "Gateway Health" $false $healthResult.Error
    }
    
    # Test 2: Proxy to Auth Service
    Write-TestStep "2" "Test gateway proxy to auth service"
    $proxyResult = Test-ApiEndpoint `
        -Method GET `
        -Url "http://localhost:8080/api/auth/.well-known/jwks.json"
    
    if ($proxyResult.Success) {
        Write-TestResult "Gateway Proxy" $true "Successfully proxied to auth-service"
    } else {
        Write-TestResult "Gateway Proxy" $false $proxyResult.Error
    }
}

# =============================================================================
# Main Execution
# =============================================================================

Write-Host ""
Write-Host "╔═══════════════════════════════════════════════════════════════════╗" -ForegroundColor Magenta
Write-Host "║         🧪 HCCVN-AI API Test Suite                               ║" -ForegroundColor Magenta
Write-Host "║         Testing all microservices...                              ║" -ForegroundColor Magenta
Write-Host "╚═══════════════════════════════════════════════════════════════════╝" -ForegroundColor Magenta
Write-Host ""

# Run all test suites
Test-AuthService
Test-UserService
Test-DataService
Test-GatewayService

# Summary
Write-Host ""
Write-Host "╔═══════════════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║         📊 Test Summary                                           ║" -ForegroundColor Cyan
Write-Host "╚═══════════════════════════════════════════════════════════════════╝" -ForegroundColor Cyan
Write-Host ""

$totalTests = $Global:TestResults.Count
$passedTests = ($Global:TestResults | Where-Object { $_.Success }).Count
$failedTests = $totalTests - $passedTests

Write-Host "Total Tests:  $totalTests" -ForegroundColor White
Write-Host "Passed:       $passedTests" -ForegroundColor Green
Write-Host "Failed:       $failedTests" -ForegroundColor $(if ($failedTests -eq 0) { "Green" } else { "Red" })

$successRate = [math]::Round(($passedTests / $totalTests) * 100, 2)
Write-Host "Success Rate: $successRate%" -ForegroundColor $(if ($successRate -eq 100) { "Green" } elseif ($successRate -ge 80) { "Yellow" } else { "Red" })

Write-Host ""

if ($failedTests -gt 0) {
    Write-Host "❌ Failed Tests:" -ForegroundColor Red
    $Global:TestResults | Where-Object { -not $_.Success } | ForEach-Object {
        Write-Host "  - $($_.TestName): $($_.Details)" -ForegroundColor Red
    }
    Write-Host ""
}

# Exit with appropriate code
exit $failedTests
