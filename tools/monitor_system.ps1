# Quick Monitoring Script (No Grafana Required)
# Checks health and performance of HCCVN services

Write-Host "`n============================================================================" -ForegroundColor Cyan
Write-Host "HCCVN PLATFORM MONITORING DASHBOARD" -ForegroundColor Cyan
Write-Host "============================================================================`n" -ForegroundColor Cyan

# Get timestamp
$timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
Write-Host "Timestamp: $timestamp`n" -ForegroundColor Yellow

# 1. POD STATUS
Write-Host "[1] POD STATUS" -ForegroundColor Green
Write-Host "─────────────────────────────────────────────────────────────────" -ForegroundColor DarkGray
kubectl get pods -n hccvn-prod -l 'app in (business-licensing,policy,audit)' -o custom-columns='NAME:.metadata.name,STATUS:.status.phase,RESTARTS:.status.containerStatuses[0].restartCount,AGE:.metadata.creationTimestamp' | Format-Table

# 2. RESOURCE USAGE
Write-Host "`n[2] RESOURCE USAGE" -ForegroundColor Green
Write-Host "─────────────────────────────────────────────────────────────────" -ForegroundColor DarkGray
try {
    kubectl top pods -n hccvn-prod -l 'app in (business-licensing,policy,audit)' 2>$null | Format-Table
} catch {
    Write-Host "  Metrics not available (metrics-server may not be installed)" -ForegroundColor Yellow
}

# 3. HEALTH CHECKS
Write-Host "`n[3] HEALTH CHECKS" -ForegroundColor Green
Write-Host "─────────────────────────────────────────────────────────────────" -ForegroundColor DarkGray

$services = @(
    @{Name="business-licensing"; Port=18090; Path="/health"},
    @{Name="policy"; Port=18091; Path="/health"},
    @{Name="audit"; Port=18092; Path="/health"}
)

foreach ($svc in $services) {
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:$($svc.Port)$($svc.Path)" -TimeoutSec 2 -UseBasicParsing 2>$null
        if ($response.StatusCode -eq 200) {
            Write-Host "  ✓ $($svc.Name.PadRight(20)) HEALTHY" -ForegroundColor Green
        }
    } catch {
        Write-Host "  ✗ $($svc.Name.PadRight(20)) UNAVAILABLE (port-forward needed?)" -ForegroundColor Red
    }
}

# 4. RECENT EVENTS (Errors/Warnings)
Write-Host "`n[4] RECENT EVENTS (Last 5 minutes)" -ForegroundColor Green
Write-Host "─────────────────────────────────────────────────────────────────" -ForegroundColor DarkGray
$events = kubectl get events -n hccvn-prod --field-selector type!=Normal --sort-by='.lastTimestamp' 2>$null | Select-Object -Last 10
if ($events) {
    $events | ForEach-Object { Write-Host "  $_" -ForegroundColor Yellow }
} else {
    Write-Host "  No warnings or errors" -ForegroundColor Green
}

# 5. DEPLOYMENT STATUS
Write-Host "`n[5] DEPLOYMENT STATUS" -ForegroundColor Green
Write-Host "─────────────────────────────────────────────────────────────────" -ForegroundColor DarkGray
kubectl get deployments -n hccvn-prod -l 'app in (business-licensing,policy,audit)' -o custom-columns='NAME:.metadata.name,READY:.status.readyReplicas/DESIRED:.spec.replicas,UP-TO-DATE:.status.updatedReplicas,AVAILABLE:.status.availableReplicas' | Format-Table

# 6. SERVICE ENDPOINTS
Write-Host "`n[6] SERVICE ENDPOINTS" -ForegroundColor Green
Write-Host "─────────────────────────────────────────────────────────────────" -ForegroundColor DarkGray
kubectl get svc -n hccvn-prod business-licensing policy audit -o custom-columns='NAME:.metadata.name,TYPE:.spec.type,CLUSTER-IP:.spec.clusterIP,PORT:.spec.ports[0].port' | Format-Table

# 7. PROMETHEUS STATUS (if running)
Write-Host "`n[7] PROMETHEUS STATUS" -ForegroundColor Green
Write-Host "─────────────────────────────────────────────────────────────────" -ForegroundColor DarkGray
$promPod = kubectl get pods -n hccvn-prod -l app=prometheus -o jsonpath='{.items[0].metadata.name}' 2>$null
if ($promPod) {
    Write-Host "  Status: Running" -ForegroundColor Green
    Write-Host "  Pod: $promPod" -ForegroundColor Gray
    Write-Host "  Access: kubectl port-forward -n hccvn-prod svc/prometheus 9090:9090" -ForegroundColor Gray
} else {
    Write-Host "  Status: Not running" -ForegroundColor Yellow
}

# 8. QUICK PERFORMANCE TEST
Write-Host "`n[8] QUICK PERFORMANCE TEST" -ForegroundColor Green
Write-Host "─────────────────────────────────────────────────────────────────" -ForegroundColor DarkGray
Write-Host "  Testing business-licensing service..." -ForegroundColor Gray

try {
    $sw = [Diagnostics.Stopwatch]::StartNew()
    $response = Invoke-WebRequest -Uri "http://localhost:18090/health" -UseBasicParsing -TimeoutSec 5 2>$null
    $sw.Stop()
    if ($response.StatusCode -eq 200) {
        $latency = $sw.ElapsedMilliseconds
        $color = if ($latency -lt 100) { "Green" } elseif ($latency -lt 500) { "Yellow" } else { "Red" }
        Write-Host "  Response time: ${latency}ms" -ForegroundColor $color
        if ($latency -lt 100) { Write-Host "  Performance: EXCELLENT ✓" -ForegroundColor Green }
        elseif ($latency -lt 500) { Write-Host "  Performance: GOOD" -ForegroundColor Yellow }
        else { Write-Host "  Performance: NEEDS ATTENTION" -ForegroundColor Red }
    }
} catch {
    Write-Host "  Cannot test (ensure port-forward is active)" -ForegroundColor Yellow
}

# 9. RECOMMENDATIONS
Write-Host "`n[9] RECOMMENDATIONS" -ForegroundColor Green
Write-Host "─────────────────────────────────────────────────────────────────" -ForegroundColor DarkGray

# Check if port-forwards are needed
$pfNeeded = $false
foreach ($svc in $services) {
    try {
        Invoke-WebRequest -Uri "http://localhost:$($svc.Port)/health" -TimeoutSec 1 -UseBasicParsing 2>$null | Out-Null
    } catch {
        $pfNeeded = $true
        break
    }
}

if ($pfNeeded) {
    Write-Host "  • Start port-forwards for testing:" -ForegroundColor Yellow
    Write-Host "    kubectl port-forward -n hccvn-prod svc/business-licensing 18090:8090 &" -ForegroundColor Gray
    Write-Host "    kubectl port-forward -n hccvn-prod svc/policy 18091:8000 &" -ForegroundColor Gray
    Write-Host "    kubectl port-forward -n hccvn-prod svc/audit 18092:8000 &" -ForegroundColor Gray
}

# Check if metrics-server is available
try {
    kubectl top nodes 2>$null | Out-Null
} catch {
    Write-Host "  • Install metrics-server for resource monitoring:" -ForegroundColor Yellow
    Write-Host "    kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/latest/download/components.yaml" -ForegroundColor Gray
}

# Check for high CPU usage pods
$highCPU = kubectl top pods -n hccvn-prod 2>$null | Select-String "m\s+[5-9][0-9]{2}Mi|m\s+[1-9]Gi"
if ($highCPU) {
    Write-Host "  • Some pods may be using high resources - consider scaling" -ForegroundColor Yellow
}

Write-Host "`n============================================================================" -ForegroundColor Cyan
Write-Host "Monitoring complete. Run this script periodically to track system health." -ForegroundColor Cyan
Write-Host "For detailed metrics, access Prometheus at: http://localhost:9090" -ForegroundColor Cyan
Write-Host "============================================================================`n" -ForegroundColor Cyan
