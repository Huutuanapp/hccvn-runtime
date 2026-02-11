# ============================================================================
# PHASE 12: Performance & Load Testing Suite
# ============================================================================
# Purpose: Measure system performance under load across all services
# Scope: Business-licensing, policy, audit services
# Metrics: Response time, throughput, resource utilization, error rate

Write-Host ""
Write-Host "============================================================================" -ForegroundColor Cyan
Write-Host "PHASE 12: PERFORMANCE & LOAD TESTING" -ForegroundColor Cyan
Write-Host "============================================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Target: business-licensing + policy + audit services" -ForegroundColor Gray
Write-Host "Time: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')" -ForegroundColor Gray
Write-Host ""

# CONFIG
$BASE_URL_BL = "http://127.0.0.1:18090"
$BASE_URL_AUDIT = "http://127.0.0.1:18092"
$BASE_URL_POLICY = "http://127.0.0.1:18091"

$PERF_RESULTS = @{
    test_start = Get-Date
    scenarios = @()
    summary = @{}
}

# Helper: Generate unique test data
function New-TestRegistration {
    param([int]$Index)
    return @{
        enterprise_name = "Performance Test Corp $Index"
        enterprise_type = "PRIVATE_ENTERPRISE"
        address = "$Index Test Street, District 1"
        phone = "+84-9-{0:D8}" -f (10000000 + $Index)
        email = "perf$Index@testcorp.vn"
        representative_citizen_id = "{0:D12}" -f (100000000000 + $Index)
        representative_full_name = "Nguyen Van Test $Index"
        charter_capital = (1000000 + ($Index * 1000))
        submission_method = "PAPER"
    } | ConvertTo-Json -Depth 10
}

# Helper: Measure execution time
function Measure-ApiCall {
    param(
        [string]$Url,
        [string]$Method = "GET",
        [string]$Body = $null,
        [string]$Description
    )
    
    $sw = [System.Diagnostics.Stopwatch]::StartNew()
    try {
        $params = @{
            Uri = $Url
            Method = $Method
            UseBasicParsing = $true
            ErrorAction = "Stop"
        }
        if ($Body) {
            $params.ContentType = "application/json"
            $params.Body = $Body
        }
        
        $response = Invoke-WebRequest @params
        $sw.Stop()
        
        return @{
            success = $true
            status_code = $response.StatusCode
            duration_ms = $sw.ElapsedMilliseconds
            response_size = $response.Content.Length
        }
    } catch {
        $sw.Stop()
        return @{
            success = $false
            status_code = $_.Exception.Response.StatusCode.value__
            duration_ms = $sw.ElapsedMilliseconds
            error = $_.Exception.Message
        }
    }
}

# ============================================================================
# SCENARIO 1: Baseline Performance (Sequential)
# ============================================================================
Write-Host "SCENARIO 1: Baseline Performance (Sequential Requests)" -ForegroundColor Yellow
Write-Host "  Measuring single-request latency..." -ForegroundColor Gray

$baseline = @{
    health_checks = @()
    registrations = @()
    audit_queries = @()
}

# Health check baseline
1..10 | ForEach-Object {
    $result = Measure-ApiCall -Url "$BASE_URL_BL/health" -Description "Health check $_"
    $baseline.health_checks += $result
    Write-Host "    Health check $_`: $($result.duration_ms)ms" -ForegroundColor DarkGray
}

# Registration baseline
1..10 | ForEach-Object {
    $payload = New-TestRegistration -Index $_
    $result = Measure-ApiCall -Url "$BASE_URL_BL/api/v1/business/registration/register" -Method POST -Body $payload -Description "Registration $_"
    $baseline.registrations += $result
    Write-Host "    Registration $_`: $($result.duration_ms)ms [$($result.status_code)]" -ForegroundColor DarkGray
    Start-Sleep -Milliseconds 100
}

# Audit query baseline
1..10 | ForEach-Object {
    $result = Measure-ApiCall -Url "$BASE_URL_AUDIT/audit/?limit=20" -Description "Audit query $_"
    $baseline.audit_queries += $result
    Write-Host "    Audit query $_`: $($result.duration_ms)ms" -ForegroundColor DarkGray
}

$avg_health = ($baseline.health_checks | Measure-Object -Property duration_ms -Average).Average
$avg_reg = ($baseline.registrations | Measure-Object -Property duration_ms -Average).Average
$avg_audit = ($baseline.audit_queries | Measure-Object -Property duration_ms -Average).Average

Write-Host ""
Write-Host "  Baseline Averages:" -ForegroundColor White
Write-Host "    Health:        $([math]::Round($avg_health, 2))ms" -ForegroundColor Cyan
Write-Host "    Registration:  $([math]::Round($avg_reg, 2))ms" -ForegroundColor Cyan
Write-Host "    Audit Query:   $([math]::Round($avg_audit, 2))ms" -ForegroundColor Cyan
Write-Host ""

$PERF_RESULTS.scenarios += @{
    name = "Baseline Sequential"
    avg_health_ms = [math]::Round($avg_health, 2)
    avg_registration_ms = [math]::Round($avg_reg, 2)
    avg_audit_query_ms = [math]::Round($avg_audit, 2)
    success_rate = (($baseline.registrations | Where-Object { $_.success }).Count / $baseline.registrations.Count) * 100
}

# ============================================================================
# SCENARIO 2: Concurrent Load Test (50 parallel requests)
# ============================================================================
Write-Host "SCENARIO 2: Concurrent Load Test (50 parallel registrations)" -ForegroundColor Yellow
Write-Host "  Starting concurrent load..." -ForegroundColor Gray

$concurrentStart = Get-Date
$jobs = @()

1..50 | ForEach-Object {
    $index = $_
    $payload = New-TestRegistration -Index (1000 + $index)
    
    $job = Start-Job -ScriptBlock {
        param($Url, $Payload)
        $sw = [System.Diagnostics.Stopwatch]::StartNew()
        try {
            $response = Invoke-WebRequest -Uri $Url -Method POST -ContentType "application/json" -Body $Payload -UseBasicParsing -ErrorAction Stop
            $sw.Stop()
            return @{
                success = $true
                status_code = $response.StatusCode
                duration_ms = $sw.ElapsedMilliseconds
            }
        } catch {
            $sw.Stop()
            return @{
                success = $false
                status_code = 0
                duration_ms = $sw.ElapsedMilliseconds
                error = $_.Exception.Message
            }
        }
    } -ArgumentList "$BASE_URL_BL/api/v1/business/registration/register", $payload
    
    $jobs += $job
}

Write-Host "  Waiting for completion..." -ForegroundColor Gray
$results = $jobs | Wait-Job | Receive-Job
$jobs | Remove-Job

$concurrentDuration = (Get-Date) - $concurrentStart
$successCount = ($results | Where-Object { $_.success }).Count
$avgLatency = ($results | Measure-Object -Property duration_ms -Average).Average
$minLatency = ($results | Measure-Object -Property duration_ms -Minimum).Minimum
$maxLatency = ($results | Measure-Object -Property duration_ms -Maximum).Maximum
$p95Latency = ($results | Sort-Object -Property duration_ms)[[math]::Floor($results.Count * 0.95)].duration_ms

Write-Host ""
Write-Host "  Load Test Results:" -ForegroundColor White
Write-Host "    Total Requests:  50" -ForegroundColor Cyan
Write-Host "    Success:         $successCount ($([math]::Round(($successCount/50)*100, 2))%)" -ForegroundColor $(if ($successCount -ge 45) { "Green" } else { "Yellow" })
Write-Host "    Total Duration:  $([math]::Round($concurrentDuration.TotalSeconds, 2))s" -ForegroundColor Cyan
Write-Host "    Throughput:      $([math]::Round(50 / $concurrentDuration.TotalSeconds, 2)) req/s" -ForegroundColor Cyan
Write-Host "    Avg Latency:     $([math]::Round($avgLatency, 2))ms" -ForegroundColor Cyan
Write-Host "    Min Latency:     $($minLatency)ms" -ForegroundColor Cyan
Write-Host "    Max Latency:     $($maxLatency)ms" -ForegroundColor Cyan
Write-Host "    P95 Latency:     $($p95Latency)ms" -ForegroundColor Cyan
Write-Host ""

$PERF_RESULTS.scenarios += @{
    name = "Concurrent Load (50)"
    total_requests = 50
    successful = $successCount
    success_rate = [math]::Round(($successCount/50)*100, 2)
    total_duration_sec = [math]::Round($concurrentDuration.TotalSeconds, 2)
    throughput_rps = [math]::Round(50 / $concurrentDuration.TotalSeconds, 2)
    avg_latency_ms = [math]::Round($avgLatency, 2)
    min_latency_ms = $minLatency
    max_latency_ms = $maxLatency
    p95_latency_ms = $p95Latency
}

# ============================================================================
# SCENARIO 3: Audit Query Performance at Scale
# ============================================================================
Write-Host "SCENARIO 3: Audit Query Performance at Scale" -ForegroundColor Yellow
Write-Host "  Testing various query sizes..." -ForegroundColor Gray

$auditPerf = @()

@(10, 20, 50, 100) | ForEach-Object {
    $limit = $_
    $queryResults = @()
    
    1..5 | ForEach-Object {
        $result = Measure-ApiCall -Url "$BASE_URL_AUDIT/audit/?limit=$limit" -Description "Audit query limit=$limit"
        $queryResults += $result
    }
    
    $avgQuery = ($queryResults | Measure-Object -Property duration_ms -Average).Average
    Write-Host "    Limit $limit`: avg $([math]::Round($avgQuery, 2))ms" -ForegroundColor Cyan
    
    $auditPerf += @{
        limit = $limit
        avg_duration_ms = [math]::Round($avgQuery, 2)
    }
}

Write-Host ""

$PERF_RESULTS.scenarios += @{
    name = "Audit Query Scale"
    queries = $auditPerf
}

# ============================================================================
# SCENARIO 4: Policy Service Response Time
# ============================================================================
Write-Host "SCENARIO 4: Policy Service Response Time" -ForegroundColor Yellow
Write-Host "  Measuring policy endpoint latency..." -ForegroundColor Gray

$policyPerf = @{
    health = @()
    rules_summary = @()
}

1..10 | ForEach-Object {
    $healthResult = Measure-ApiCall -Url "$BASE_URL_POLICY/health" -Description "Policy health $_"
    $policyPerf.health += $healthResult
    
    $rulesResult = Measure-ApiCall -Url "$BASE_URL_POLICY/api/v1/business/rules/summary" -Description "Rules summary $_"
    $policyPerf.rules_summary += $rulesResult
    
    Write-Host "    Request $_`: Health=$($healthResult.duration_ms)ms, Rules=$($rulesResult.duration_ms)ms" -ForegroundColor DarkGray
}

$avgPolicyHealth = ($policyPerf.health | Measure-Object -Property duration_ms -Average).Average
$avgPolicyRules = ($policyPerf.rules_summary | Measure-Object -Property duration_ms -Average).Average

Write-Host ""
Write-Host "  Policy Service Averages:" -ForegroundColor White
Write-Host "    Health:         $([math]::Round($avgPolicyHealth, 2))ms" -ForegroundColor Cyan
Write-Host "    Rules Summary:  $([math]::Round($avgPolicyRules, 2))ms" -ForegroundColor Cyan
Write-Host ""

$PERF_RESULTS.scenarios += @{
    name = "Policy Service"
    avg_health_ms = [math]::Round($avgPolicyHealth, 2)
    avg_rules_summary_ms = [math]::Round($avgPolicyRules, 2)
}

# ============================================================================
# SCENARIO 5: End-to-End Flow Performance
# ============================================================================
Write-Host "SCENARIO 5: End-to-End Flow Performance (Registration + Audit)" -ForegroundColor Yellow
Write-Host "  Measuring complete workflow latency..." -ForegroundColor Gray

$e2eResults = @()

1..10 | ForEach-Object {
    $e2eStart = Get-Date
    $regPayload = New-TestRegistration -Index (2000 + $_)
    
    # Step 1: Registration
    $regResult = Measure-ApiCall -Url "$BASE_URL_BL/api/v1/business/registration/register" -Method POST -Body $regPayload
    
    # Step 2: Wait for audit propagation
    Start-Sleep -Milliseconds 500
    
    # Step 3: Query audit
    $auditResult = Measure-ApiCall -Url "$BASE_URL_AUDIT/audit/?limit=5"
    
    $e2eDuration = ((Get-Date) - $e2eStart).TotalMilliseconds
    
    $e2eResults += @{
        total_ms = $e2eDuration
        registration_ms = $regResult.duration_ms
        audit_query_ms = $auditResult.duration_ms
        success = $regResult.success -and $auditResult.success
    }
    
    Write-Host "    Flow $_`: $([math]::Round($e2eDuration, 2))ms (Reg: $($regResult.duration_ms)ms, Audit: $($auditResult.duration_ms)ms)" -ForegroundColor DarkGray
}

$avgE2E = ($e2eResults | Measure-Object -Property total_ms -Average).Average
$e2eSuccessRate = (($e2eResults | Where-Object { $_.success }).Count / $e2eResults.Count) * 100

Write-Host ""
Write-Host "  End-to-End Averages:" -ForegroundColor White
Write-Host "    Total Flow:     $([math]::Round($avgE2E, 2))ms" -ForegroundColor Cyan
Write-Host "    Success Rate:   $([math]::Round($e2eSuccessRate, 2))%" -ForegroundColor $(if ($e2eSuccessRate -gt 90) { "Green" } else { "Yellow" })
Write-Host ""

$PERF_RESULTS.scenarios += @{
    name = "End-to-End Flow"
    avg_total_ms = [math]::Round($avgE2E, 2)
    success_rate = [math]::Round($e2eSuccessRate, 2)
}

# ============================================================================
# SUMMARY & RECOMMENDATIONS
# ============================================================================
$PERF_RESULTS.test_end = Get-Date
$PERF_RESULTS.total_duration_sec = ($PERF_RESULTS.test_end - $PERF_RESULTS.test_start).TotalSeconds

Write-Host "============================================================================" -ForegroundColor Cyan
Write-Host "PHASE 12 PERFORMANCE TEST RESULTS" -ForegroundColor Cyan
Write-Host "============================================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Test Duration: $([math]::Round($PERF_RESULTS.total_duration_sec, 2))s" -ForegroundColor White
Write-Host ""

Write-Host "Key Performance Indicators:" -ForegroundColor White
Write-Host "  Baseline Registration:     $([math]::Round($avg_reg, 2))ms" -ForegroundColor Cyan
Write-Host "  Concurrent Throughput:     $([math]::Round(50 / $concurrentDuration.TotalSeconds, 2)) req/s" -ForegroundColor Cyan
Write-Host "  Concurrent Success Rate:   $([math]::Round(($successCount/50)*100, 2))%" -ForegroundColor $(if ($successCount -ge 45) { "Green" } else { "Yellow" })
Write-Host "  P95 Latency (Load):        $($p95Latency)ms" -ForegroundColor Cyan
Write-Host "  End-to-End Flow:           $([math]::Round($avgE2E, 2))ms" -ForegroundColor Cyan
Write-Host ""

Write-Host "Performance Assessment:" -ForegroundColor White
if ($avg_reg -lt 1000 -and $successCount -ge 45 -and $p95Latency -lt 3000) {
    Write-Host "  [EXCELLENT] System performing well under load" -ForegroundColor Green
    Write-Host "  - Response times within acceptable limits" -ForegroundColor Green
    Write-Host "  - High success rate under concurrent load" -ForegroundColor Green
    Write-Host "  - Ready for production traffic" -ForegroundColor Green
} elseif ($avg_reg -lt 2000 -and $successCount -ge 40) {
    Write-Host "  [GOOD] System performing adequately" -ForegroundColor Yellow
    Write-Host "  - Response times acceptable" -ForegroundColor Yellow
    Write-Host "  - Consider scaling for higher loads" -ForegroundColor Yellow
} else {
    Write-Host "  [NEEDS IMPROVEMENT] Performance issues detected" -ForegroundColor Red
    Write-Host "  - Review resource allocation" -ForegroundColor Red
    Write-Host "  - Check database connection pooling" -ForegroundColor Red
    Write-Host "  - Consider horizontal scaling" -ForegroundColor Red
}
Write-Host ""

# Recommendations
Write-Host "Recommendations:" -ForegroundColor White
if ($p95Latency -gt 2000) {
    Write-Host "  - High P95 latency detected: Review database queries" -ForegroundColor Yellow
}
if ($successCount -lt 48) {
    Write-Host "  - Some requests failed: Check error logs for patterns" -ForegroundColor Yellow
}
if ($avgPolicyRules -gt 500) {
    Write-Host "  - Policy service slow: Consider caching rules summary" -ForegroundColor Yellow
}
Write-Host "  - Monitor Kubernetes resource usage (next step)" -ForegroundColor Cyan
Write-Host "  - Set up Prometheus metrics for continuous monitoring" -ForegroundColor Cyan
Write-Host ""

# Export results
$exportData = $PERF_RESULTS | ConvertTo-Json -Depth 10
$exportData | Out-File -FilePath "d:\HCCVN-AI\phase12_performance_results.json" -Force

Write-Host "Results exported to: phase12_performance_results.json" -ForegroundColor Gray
Write-Host ""
Write-Host "Next: Check Kubernetes resource utilization" -ForegroundColor Cyan
Write-Host "Run: kubectl top pods -n hccvn-prod" -ForegroundColor Gray
Write-Host ""
