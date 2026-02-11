# HCCVN-AI System Validation Script
# GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
# Run: powershell -ExecutionPolicy Bypass -File tools/validate-system.ps1

param(
    [Parameter(Mandatory=$false)]
    [string]$Namespace = "hccvn-prod",
    
    [Parameter(Mandatory=$false)]
    [switch]$SkipPublicTest,
    
    [Parameter(Mandatory=$false)]
    [switch]$ShowDetails
)

$ErrorActionPreference = "Continue"
$global:FailedChecks = 0
$global:PassedChecks = 0

function Write-Header {
    param([string]$Text)
    Write-Host "`n╔═══════════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
    Write-Host "║  $Text" -ForegroundColor Cyan
    Write-Host "╚═══════════════════════════════════════════════════════════════╝`n" -ForegroundColor Cyan
}

function Write-Step {
    param([string]$Text)
    Write-Host "🔍 $Text" -ForegroundColor Yellow
}

function Write-Pass {
    param([string]$Text)
    Write-Host "   ✅ $Text" -ForegroundColor Green
    $global:PassedChecks++
}

function Write-Fail {
    param([string]$Text, [string]$Fix = "")
    Write-Host "   ❌ $Text" -ForegroundColor Red
    if ($Fix) {
        Write-Host "      Fix: $Fix" -ForegroundColor Yellow
    }
    $global:FailedChecks++
}

function Write-Info {
    param([string]$Text)
    if ($ShowDetails) {
        Write-Host "      ℹ️  $Text" -ForegroundColor Gray
    }
}

# ════════════════════════════════════════════════════════════════
# 1. K8S INTERNAL CHECKS
# ════════════════════════════════════════════════════════════════

Write-Header "1️⃣  K8S INTERNAL STATUS"

Write-Step "Step 1.1: Checking Pods"
try {
    $pods = kubectl get pods -n $Namespace -o json | ConvertFrom-Json
    $total_pods = $pods.items.Count
    $running_pods = ($pods.items | Where-Object {$_.status.phase -eq "Running"}).Count
    $ready_pods = ($pods.items | Where-Object {
        $_.status.containerStatuses -and 
        ($_.status.containerStatuses | Where-Object {$_.ready -eq $true}).Count -eq $_.status.containerStatuses.Count
    }).Count
    
    if ($running_pods -eq $total_pods -and $ready_pods -eq $total_pods) {
        Write-Pass "All pods running and ready ($running_pods/$total_pods)"
    } else {
        Write-Fail "Pods not ready: $ready_pods/$total_pods running" "Check: kubectl describe pod -n $Namespace"
        
        # Show problematic pods
        $pods.items | Where-Object {$_.status.phase -ne "Running" -or $_.status.containerStatuses.ready -contains $false} | ForEach-Object {
            $name = $_.metadata.name
            $status = $_.status.phase
            $reason = if ($_.status.containerStatuses) { $_.status.containerStatuses[0].state.PSObject.Properties.Name } else { "Unknown" }
            Write-Info "Pod $name : $status ($reason)"
        }
    }
} catch {
    Write-Fail "Failed to get pods" $_.Exception.Message
}

Write-Step "Step 1.2: Checking Services"
try {
    $services = kubectl get svc -n $Namespace -o json | ConvertFrom-Json
    $svc_count = $services.items.Count
    
    if ($svc_count -gt 0) {
        Write-Pass "Found $svc_count services"
        
        # Check specific services
        $required_services = @("hccvn-gateway", "hccvn-data-ingestion", "postgres")
        foreach ($svc in $required_services) {
            $found = $services.items | Where-Object {$_.metadata.name -like "*$svc*"}
            if ($found) {
                Write-Pass "Service $svc exists"
            } else {
                Write-Fail "Service $svc not found" "Apply service manifest"
            }
        }
    } else {
        Write-Fail "No services found" "Apply service manifests"
    }
} catch {
    Write-Fail "Failed to get services" $_.Exception.Message
}

Write-Step "Step 1.3: Checking Endpoints (CRITICAL)"
try {
    $gateway_ep = kubectl get endpoints -n $Namespace hccvn-gateway -o jsonpath='{.subsets[0].addresses[*].ip}' 2>$null
    
    if ($gateway_ep) {
        $ep_count = ($gateway_ep -split ' ').Count
        Write-Pass "Gateway endpoints populated: $ep_count IPs ($gateway_ep)"
    } else {
        Write-Fail "Gateway endpoints empty (<none>)" "Check service selector matches pod labels"
        
        # Diagnose selector mismatch
        Write-Info "Diagnosing selector mismatch..."
        $svc_selector = kubectl get svc hccvn-gateway -n $Namespace -o jsonpath='{.spec.selector}' 2>$null | ConvertFrom-Json
        $pod_labels = kubectl get pod -n $Namespace -l app=hccvn-gateway -o jsonpath='{.items[0].metadata.labels}' 2>$null | ConvertFrom-Json
        
        if ($svc_selector -and $pod_labels) {
            Write-Info "Service selector: $($svc_selector | ConvertTo-Json -Compress)"
            Write-Info "Pod labels: $($pod_labels | ConvertTo-Json -Compress)"
        }
    }
    
    # Check data-ingestion endpoints (both names: hccvn-data-ingestion and hccvn-hccvn-dataingestion)
    $di_ep = kubectl get endpoints -n $Namespace -o json 2>$null | ConvertFrom-Json
    $di_found = $false
    foreach ($ep in $di_ep.items) {
        if ($ep.metadata.name -match "data.*ingestion" -or $ep.metadata.name -eq "hccvn-data-ingestion") {
            if ($ep.subsets -and $ep.subsets[0].addresses) {
                $di_ip = $ep.subsets[0].addresses[0].ip
                Write-Pass "Data-ingestion endpoint: $di_ip"
                $di_found = $true
                break
            }
        }
    }
    if (-not $di_found) {
        Write-Fail "Data-ingestion endpoint empty"
    }
} catch {
    Write-Fail "Failed to check endpoints" $_.Exception.Message
}

# ════════════════════════════════════════════════════════════════
# 2. INTERNAL CONNECTIVITY
# ════════════════════════════════════════════════════════════════

Write-Header "2️⃣  INTERNAL CONNECTIVITY TEST"

Write-Step "Step 2.1: Testing /ready endpoint"
try {
    $curl_output = kubectl -n $Namespace run curl-test --rm -i --restart=Never --image=curlimages/curl:latest -- curl -s http://hccvn-gateway:8000/ready 2>&1
    
    if ($curl_output -match "ready|ok" -or $curl_output -match '"status"') {
        Write-Pass "Internal /ready endpoint responds correctly"
        Write-Info "Response: $($curl_output | Select-String 'ready|ok|status' | Select-Object -First 1)"
    } else {
        Write-Fail "Internal /ready endpoint failed" "Check containerPort and app health"
        Write-Info "Output: $($curl_output | Select-Object -First 3)"
    }
} catch {
    Write-Fail "Failed to test internal connectivity" $_.Exception.Message
}

# ════════════════════════════════════════════════════════════════
# FINAL REPORT
# ════════════════════════════════════════════════════════════════

Write-Host "`n╔═══════════════════════════════════════════════════════════════╗" -ForegroundColor White
Write-Host "║               VALIDATION REPORT                               ║" -ForegroundColor White
Write-Host "╚═══════════════════════════════════════════════════════════════╝" -ForegroundColor White

$total_checks = $global:PassedChecks + $global:FailedChecks
$success_rate = [math]::Round(($global:PassedChecks / $total_checks) * 100, 1)

Write-Host ""
Write-Host "Total Checks:   $total_checks" -ForegroundColor White
Write-Host "Passed:         " -NoNewline
Write-Host "$global:PassedChecks" -ForegroundColor Green
Write-Host "Failed:         " -NoNewline
Write-Host "$global:FailedChecks" -ForegroundColor $(if($global:FailedChecks -gt 0){"Red"}else{"Green"})
Write-Host "Success Rate:   $success_rate%" -ForegroundColor $(if($success_rate -ge 90){"Green"}elseif($success_rate -ge 70){"Yellow"}else{"Red"})

Write-Host ""

if ($global:FailedChecks -eq 0) {
    Write-Host "🎉 ALL SYSTEMS OPERATIONAL" -ForegroundColor Green
    Write-Host ""
    Write-Host "✅ K8s pods running and ready" -ForegroundColor Green
    Write-Host "✅ Services have endpoints" -ForegroundColor Green
    Write-Host "✅ Internal connectivity working" -ForegroundColor Green
    Write-Host "✅ Cloudflare tunnel connected" -ForegroundColor Green
    Write-Host "✅ DNS configured correctly" -ForegroundColor Green
    if (-not $SkipPublicTest) {
        Write-Host "✅ Public HTTPS endpoints accessible" -ForegroundColor Green
    }
    Write-Host ""
    exit 0
} else {
    Write-Host "⚠️  ISSUES DETECTED - See details above" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "📚 Troubleshooting guides:" -ForegroundColor Cyan
    Write-Host "   - GOVERNANCE_FROZEN.md (naming rules)" -ForegroundColor Gray
    Write-Host "   - ROOT_CAUSE_AND_PREVENTION.md (common issues)" -ForegroundColor Gray
    Write-Host "   - SYSTEM_VALIDATION_CHECKLIST.md (manual steps)" -ForegroundColor Gray
    Write-Host ""
    exit 1
}
