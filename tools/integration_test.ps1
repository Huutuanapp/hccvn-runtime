# GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
# Integration Test Script
# EN: End-to-end integration tests for HCCVN-AI services
# VI: Kiểm tra tích hợp đầu cuối cho dịch vụ HCCVN-AI

param(
    [switch]$SkipKubernetes,
    [switch]$SkipDocker,
    [switch]$SkipMetrics
)

$ErrorActionPreference = "Continue"
$testResults = @()

function Test-Endpoint {
    param($Name, $Url, $ExpectedStatus = 200)
    
    try {
        $response = Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec 5 -ErrorAction Stop
        if ($response.StatusCode -eq $ExpectedStatus) {
            Write-Host "[PASS] $Name - HTTP $($response.StatusCode)" -ForegroundColor Green
            $script:testResults += @{Test=$Name; Status="PASS"; Details="HTTP $($response.StatusCode)"}
            return $true
        } else {
            Write-Host "[FAIL] $Name - HTTP $($response.StatusCode) (expected $ExpectedStatus)" -ForegroundColor Red
            $script:testResults += @{Test=$Name; Status="FAIL"; Details="HTTP $($response.StatusCode)"}
            return $false
        }
    } catch {
        Write-Host "[FAIL] $Name - $($_.Exception.Message)" -ForegroundColor Red
        $script:testResults += @{Test=$Name; Status="FAIL"; Details=$_.Exception.Message}
        return $false
    }
}

function Test-DockerContainer {
    param($Name)
    
    $status = docker inspect -f '{{.State.Status}}' $Name 2>$null
    if ($LASTEXITCODE -eq 0 -and $status -eq "running") {
        Write-Host "[PASS] Container $Name - running" -ForegroundColor Green
        $script:testResults += @{Test="Container: $Name"; Status="PASS"; Details="running"}
        return $true
    } else {
        Write-Host "[FAIL] Container $Name - not running" -ForegroundColor Red
        $script:testResults += @{Test="Container: $Name"; Status="FAIL"; Details="not running"}
        return $false
    }
}

function Test-K8sPod {
    param($Label, $Namespace = "hccvn-prod")
    
    $pods = kubectl get pods -n $Namespace -l $Label --no-headers 2>&1
    if ($LASTEXITCODE -eq 0) {
        $podLine = $pods | Select-Object -First 1
        $fields = $podLine -split '\s+'
        $ready = $fields[1]
        $status = $fields[2]
        
        if ($status -eq "Running" -and $ready -match "1/1") {
            Write-Host "[PASS] K8s Pod $Label - Running (1/1)" -ForegroundColor Green
            $script:testResults += @{Test="K8s Pod: $Label"; Status="PASS"; Details="Running"}
            return $true
        } else {
            Write-Host "[FAIL] K8s Pod $Label - $status ($ready)" -ForegroundColor Red
            $script:testResults += @{Test="K8s Pod: $Label"; Status="FAIL"; Details="$status ($ready)"}
            return $false
        }
    } else {
        Write-Host "[FAIL] K8s Pod $Label - not found" -ForegroundColor Red
        $script:testResults += @{Test="K8s Pod: $Label"; Status="FAIL"; Details="not found"}
        return $false
    }
}

Write-Host "`n===== HCCVN-AI Integration Tests =====" -ForegroundColor Cyan
Write-Host "Started: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')" -ForegroundColor Gray
Write-Host ""

# Test 1: Docker Containers
if (-not $SkipDocker) {
    Write-Host "`n[TEST SUITE] Docker Containers" -ForegroundColor Yellow
    Test-DockerContainer "hccvn-cloudflare"
    Test-DockerContainer "hccvn-gateway-service"
    Test-DockerContainer "hccvn-frontend-web"
    Test-DockerContainer "hccvn-mongodb"
    Test-DockerContainer "hccvn-postgres"
}

# Test 2: Kubernetes Pods
if (-not $SkipKubernetes) {
    Write-Host "`n[TEST SUITE] Kubernetes Pods" -ForegroundColor Yellow
    Test-K8sPod "app=policy"
    Test-K8sPod "app=business-licensing"
    Test-K8sPod "app=prometheus"
    Test-K8sPod "app=grafana"
}

# Test 3: Service Health Endpoints
Write-Host "`n[TEST SUITE] Service Health Endpoints" -ForegroundColor Yellow
Test-Endpoint "Gateway Health" "http://localhost:8000/health"
Test-Endpoint "Frontend" "http://localhost:3000"

# Test 4: Metrics Endpoints (requires port-forward)
if (-not $SkipMetrics) {
    Write-Host "`n[TEST SUITE] Metrics Endpoints" -ForegroundColor Yellow
    
    # Check if port-forwards are active
    $policyPort = netstat -an | Select-String ":18091.*LISTENING"
    $blPort = netstat -an | Select-String ":18090.*LISTENING"
    
    if ($policyPort) {
        Test-Endpoint "Policy Service Metrics" "http://localhost:18091/metrics"
    } else {
        Write-Host "[SKIP] Policy Service Metrics - port-forward not active" -ForegroundColor Yellow
    }
    
    if ($blPort) {
        Test-Endpoint "Business Licensing Metrics" "http://localhost:18090/metrics"
    } else {
        Write-Host "[SKIP] Business Licensing Metrics - port-forward not active" -ForegroundColor Yellow
    }
    
    # Check Prometheus
    $promPort = netstat -an | Select-String ":19090.*LISTENING"
    if ($promPort) {
        Test-Endpoint "Prometheus API" "http://localhost:19090/-/healthy"
        
        # Check if targets are being scraped
        try {
            $response = Invoke-RestMethod -Uri "http://localhost:19090/api/v1/targets" -TimeoutSec 5
            $upTargets = $response.data.activeTargets | Where-Object { $_.health -eq "up" -and $_.scrapePool -match "policy|business" }
            if ($upTargets.Count -ge 2) {
                Write-Host "[PASS] Prometheus Scraping - $($upTargets.Count) targets up" -ForegroundColor Green
                $script:testResults += @{Test="Prometheus Scraping"; Status="PASS"; Details="$($upTargets.Count) targets"}
            } else {
                Write-Host "[FAIL] Prometheus Scraping - only $($upTargets.Count) targets up" -ForegroundColor Red
                $script:testResults += @{Test="Prometheus Scraping"; Status="FAIL"; Details="$($upTargets.Count) targets"}
            }
        } catch {
            Write-Host "[FAIL] Prometheus Targets - $($_.Exception.Message)" -ForegroundColor Red
        }
    } else {
        Write-Host "[SKIP] Prometheus tests - port-forward not active" -ForegroundColor Yellow
    }
    
    # Check Grafana
    $grafanaPort = netstat -an | Select-String ":13000.*LISTENING"
    if ($grafanaPort) {
        Test-Endpoint "Grafana Health" "http://localhost:13000/api/health"
    } else {
        Write-Host "[SKIP] Grafana tests - port-forward not active" -ForegroundColor Yellow
    }
}

# Test 5: Cloudflare Tunnel
Write-Host "`n[TEST SUITE] Cloudflare Tunnel" -ForegroundColor Yellow
$cfLogs = docker logs --tail 50 hccvn-cloudflare 2>&1 | Select-String "Registered tunnel connection"
if ($cfLogs -and $cfLogs.Count -ge 3) {
    Write-Host "[PASS] Cloudflare Tunnel - $($cfLogs.Count) connections active" -ForegroundColor Green
    $script:testResults += @{Test="Cloudflare Tunnel"; Status="PASS"; Details="$($cfLogs.Count) connections"}
} elseif ($cfLogs) {
    Write-Host "[WARN] Cloudflare Tunnel - only $($cfLogs.Count) connections" -ForegroundColor Yellow
    $script:testResults += @{Test="Cloudflare Tunnel"; Status="WARN"; Details="$($cfLogs.Count) connections"}
} else {
    Write-Host "[FAIL] Cloudflare Tunnel - no active connections" -ForegroundColor Red
    $script:testResults += @{Test="Cloudflare Tunnel"; Status="FAIL"; Details="no connections"}
}

# Test 6: Docker Network Connectivity
Write-Host "`n[TEST SUITE] Docker Network Connectivity" -ForegroundColor Yellow
try {
    $ncTest = docker exec hccvn-frontend-web sh -c "nc -zv hccvn-gateway-service 8000 2>&1" 2>$null
    if ($ncTest -match "open") {
        Write-Host "[PASS] Frontend -> Gateway connectivity" -ForegroundColor Green
        $script:testResults += @{Test="Network: Frontend->Gateway"; Status="PASS"; Details="connected"}
    } else {
        Write-Host "[FAIL] Frontend -> Gateway connectivity" -ForegroundColor Red
        $script:testResults += @{Test="Network: Frontend->Gateway"; Status="FAIL"; Details="not connected"}
    }
} catch {
    Write-Host "[FAIL] Network connectivity test - $($_.Exception.Message)" -ForegroundColor Red
}

# Summary
Write-Host "`n===== Test Summary =====" -ForegroundColor Cyan
$totalTests = $testResults.Count
$passedTests = ($testResults | Where-Object { $_.Status -eq "PASS" }).Count
$failedTests = ($testResults | Where-Object { $_.Status -eq "FAIL" }).Count
$warnTests = ($testResults | Where-Object { $_.Status -eq "WARN" }).Count

Write-Host "Total Tests: $totalTests" -ForegroundColor Gray
Write-Host "Passed: $passedTests" -ForegroundColor Green
Write-Host "Failed: $failedTests" -ForegroundColor Red
if ($warnTests -gt 0) {
    Write-Host "Warnings: $warnTests" -ForegroundColor Yellow
}

$successRate = [math]::Round(($passedTests / $totalTests) * 100, 2)
Write-Host "Success Rate: $successRate%" -ForegroundColor $(if ($successRate -ge 90) { "Green" } elseif ($successRate -ge 70) { "Yellow" } else { "Red" })

Write-Host "`nCompleted: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')" -ForegroundColor Gray
Write-Host "========================`n" -ForegroundColor Cyan

# Exit code based on results
if ($failedTests -eq 0) {
    exit 0
} else {
    exit 1
}
