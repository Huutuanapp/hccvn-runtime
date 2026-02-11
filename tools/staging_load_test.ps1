#!/usr/bin/env pwsh
<#
.SYNOPSIS
    Empirical load test for data-ingestion-service on staging
    Tests DB pool metrics under concurrent load WITHOUT restarting service
    
.DESCRIPTION
    1. Checks connectivity (DNS + TCP)
    2. Reads baseline metrics (before load)
    3. Creates 10MB test file
    4. Sends 20 concurrent upload requests
    5. Reads metrics after load (shows DB pool behavior)
    6. Cleans up test file
    
.NOTES
    NO restart, NO config changes, NO Cloudflare edits
    Only reads runtime DB pool metrics
#>

# === CONFIGURATION ===
$env:STAGING_URL   = "https://app.homefix.id.vn"
$env:STAGING_TOKEN = "<YOUR_JWT_TOKEN_HERE>"  # ⚠️ REPLACE THIS

# === VALIDATION ===
if ($env:STAGING_TOKEN -eq "<YOUR_JWT_TOKEN_HERE>") {
    Write-Host "[ERROR] Please set your JWT token in the script" -ForegroundColor Red
    Write-Host "`nTo get token:"
    Write-Host "  1. Login to staging: https://app.homefix.id.vn"
    Write-Host "  2. OR: curl -X POST https://app.homefix.id.vn/api/v1/auth/login -H 'Content-Type: application/json' -d '{""username"":""admin"",""password"":""...""}'`n"
    exit 1
}

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "Staging Load Test - DB Pool Metrics" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

# === STEP 1: Connectivity Check ===
Write-Host "[1/6] Connectivity Check" -ForegroundColor Yellow
Write-Host "------------------------"

Write-Host "  DNS: " -NoNewline
$dns = nslookup app.homefix.id.vn 2>&1 | Select-String "Address"
if ($dns) {
    Write-Host "OK" -ForegroundColor Green
} else {
    Write-Host "FAIL" -ForegroundColor Red
    exit 1
}

Write-Host "  TCP 443: " -NoNewline
$tcp = Test-NetConnection app.homefix.id.vn -Port 443 -WarningAction SilentlyContinue
if ($tcp.TcpTestSucceeded) {
    Write-Host "OK" -ForegroundColor Green
} else {
    Write-Host "FAIL" -ForegroundColor Red
    exit 1
}

# === STEP 2: Baseline Metrics (Before Load) ===
Write-Host "`n[2/6] Baseline Metrics (Before Load)" -ForegroundColor Yellow
Write-Host "--------------------------------------"

try {
    $baseline = curl -k -s `
        -H "Authorization: Bearer $env:STAGING_TOKEN" `
        "$env:STAGING_URL/metrics" 2>&1
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "  [+] Metrics endpoint accessible" -ForegroundColor Green
        
        $poolMetrics = $baseline | Select-String "db_pool_|db_query_seconds_count"
        if ($poolMetrics) {
            Write-Host "`n  Baseline DB Pool State:" -ForegroundColor Cyan
            $poolMetrics | ForEach-Object { Write-Host "    $_" }
        } else {
            Write-Host "  [!] WARNING: No db_pool metrics found" -ForegroundColor Yellow
            Write-Host "  [!] Instrumentation may not be deployed" -ForegroundColor Yellow
        }
    } else {
        Write-Host "  [!] WARNING: Cannot access /metrics endpoint" -ForegroundColor Yellow
        Write-Host "  [!] Continuing anyway (will test /api/v1/ingestion/upload)" -ForegroundColor Yellow
    }
} catch {
    Write-Host "  [!] Baseline metrics failed: $($_.Exception.Message)" -ForegroundColor Yellow
}

# === STEP 3: Create Test File ===
Write-Host "`n[3/6] Creating Test File (10MB)" -ForegroundColor Yellow
Write-Host "---------------------------------"

$testFile = "test10mb.bin"
if (Test-Path $testFile) {
    Remove-Item $testFile -Force
}

fsutil file createnew $testFile 10485760 | Out-Null
if (Test-Path $testFile) {
    Write-Host "  [+] Created: $testFile (10MB)" -ForegroundColor Green
} else {
    Write-Host "  [!] ERROR: Failed to create test file" -ForegroundColor Red
    exit 1
}

# === STEP 4: Empirical Load Test (20 Concurrent) ===
Write-Host "`n[4/6] Empirical Load Test (20 Concurrent Uploads)" -ForegroundColor Yellow
Write-Host "---------------------------------------------------"
Write-Host "  Starting parallel upload jobs..." -ForegroundColor Cyan

$startTime = Get-Date

# Run 20 concurrent uploads
$jobs = 1..20 | ForEach-Object {
    Start-Job -ScriptBlock {
        param($url, $token, $file, $id)
        
        try {
            $result = curl -k -s `
                -H "Authorization: Bearer $token" `
                -F "file=@$file" `
                "$url/api/v1/ingestion/upload" 2>&1
            
            return @{
                Id = $id
                Success = $LASTEXITCODE -eq 0
                Output = $result
            }
        } catch {
            return @{
                Id = $id
                Success = $false
                Error = $_.Exception.Message
            }
        }
    } -ArgumentList $env:STAGING_URL, $env:STAGING_TOKEN, $testFile, $_
}

Write-Host "  [+] $($jobs.Count) jobs launched" -ForegroundColor Green
Write-Host "  [+] Waiting for completion..." -ForegroundColor Cyan

# Wait for all jobs with progress
$completed = 0
while ($jobs | Where-Object { $_.State -eq 'Running' }) {
    $running = ($jobs | Where-Object { $_.State -eq 'Running' }).Count
    $newCompleted = 20 - $running
    
    if ($newCompleted -ne $completed) {
        $completed = $newCompleted
        Write-Host "    Progress: $completed / 20 completed" -ForegroundColor Gray
    }
    
    Start-Sleep -Milliseconds 500
}

$endTime = Get-Date
$duration = ($endTime - $startTime).TotalSeconds

# Collect results
$results = $jobs | Receive-Job
$success = ($results | Where-Object { $_.Success }).Count
$failed = $results.Count - $success

Write-Host "`n  Results:" -ForegroundColor Cyan
Write-Host "    Duration: $([math]::Round($duration, 2))s" -ForegroundColor White
Write-Host "    Success:  $success / 20" -ForegroundColor Green
Write-Host "    Failed:   $failed / 20" -ForegroundColor $(if($failed -gt 0){"Red"}else{"Green"})

# Cleanup jobs
$jobs | Remove-Job -Force

# === STEP 5: Post-Load Metrics (After Load) ===
Write-Host "`n[5/6] Post-Load Metrics (After Load)" -ForegroundColor Yellow
Write-Host "-------------------------------------"
Write-Host "  Waiting 2s for metrics to update..." -ForegroundColor Gray
Start-Sleep -Seconds 2

try {
    $postLoad = curl -k -s `
        -H "Authorization: Bearer $env:STAGING_TOKEN" `
        "$env:STAGING_URL/metrics" 2>&1
    
    if ($LASTEXITCODE -eq 0) {
        $poolMetrics = $postLoad | Select-String "db_pool_|db_query_seconds_count"
        
        if ($poolMetrics) {
            Write-Host "`n  Post-Load DB Pool State:" -ForegroundColor Cyan
            $poolMetrics | ForEach-Object { Write-Host "    $_" }
            
            # Check for saturation signals
            Write-Host "`n  Saturation Analysis:" -ForegroundColor Cyan
            
            $activeConns = ($postLoad | Select-String "^db_pool_active_connections\s+(\d+)" | ForEach-Object { $_.Matches.Groups[1].Value }) -as [int]
            $overflow = ($postLoad | Select-String "^db_pool_overflow_connections\s+(\d+)" | ForEach-Object { $_.Matches.Groups[1].Value }) -as [int]
            $queued = ($postLoad | Select-String "^db_pool_queued_requests\s+(\d+)" | ForEach-Object { $_.Matches.Groups[1].Value }) -as [int]
            
            if ($activeConns) {
                $status = if ($activeConns -gt 150) { "[WARNING]" } elseif ($activeConns -gt 180) { "[CRITICAL]" } else { "[OK]" }
                Write-Host "    Active Connections: $activeConns $status" -ForegroundColor $(if($activeConns -gt 150){"Yellow"}else{"Green"})
            }
            
            if ($overflow -ne $null) {
                $status = if ($overflow -gt 0) { "[ALERT]" } else { "[OK]" }
                Write-Host "    Overflow: $overflow $status" -ForegroundColor $(if($overflow -gt 0){"Red"}else{"Green"})
            }
            
            if ($queued -ne $null) {
                $status = if ($queued -gt 5) { "[ALERT]" } elseif ($queued -gt 0) { "[WARNING]" } else { "[OK]" }
                Write-Host "    Queued Requests: $queued $status" -ForegroundColor $(if($queued -gt 5){"Red"}elseif($queued -gt 0){"Yellow"}else{"Green"})
            }
            
        } else {
            Write-Host "  [!] WARNING: No db_pool metrics found in response" -ForegroundColor Yellow
            Write-Host "  [!] Check if instrumentation is deployed in staging pod" -ForegroundColor Yellow
        }
    } else {
        Write-Host "  [!] Cannot access /metrics endpoint" -ForegroundColor Yellow
    }
} catch {
    Write-Host "  [!] Post-load metrics failed: $($_.Exception.Message)" -ForegroundColor Yellow
}

# === STEP 6: Cleanup ===
Write-Host "`n[6/6] Cleanup" -ForegroundColor Yellow
Write-Host "-------------"

if (Test-Path $testFile) {
    Remove-Item $testFile -Force
    Write-Host "  [+] Removed: $testFile" -ForegroundColor Green
}

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "Load Test Complete" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

Write-Host "Summary:" -ForegroundColor White
Write-Host "  - Uploaded: 20 concurrent requests (10MB each)"
Write-Host "  - Duration: $([math]::Round($duration, 2))s"
Write-Host "  - Success Rate: $($success)/20 ($([math]::Round($success/20*100, 1))%)"
Write-Host "  - NO restart, NO config changes"
Write-Host "  - Empirical DB pool metrics captured`n"
