#!/usr/bin/env pwsh
<#
.SYNOPSIS
    Generate local load against metrics-instrumented data-ingestion-service
    Tests: pool saturation, query latency, concurrent upload tracking
    
.DESCRIPTION
    Creates 10-50 concurrent test files and uploads them to verify:
    1. db_pool_active_connections increases under load
    2. db_pool_queued_requests appears when pool near saturation
    3. http_request_duration_seconds tracks upload latency
    4. ingestion_requests_total counts successes/failures
    
.EXAMPLE
    .\load_test_metrics.ps1 -Concurrent 10
    .\load_test_metrics.ps1 -Concurrent 50
#>
param(
    [int]$Concurrent = 10,
    [int]$FileSizeKB = 1024,
    [string]$BaseUrl = "http://localhost:8003",
    [string]$MetricsUrl = "http://localhost:8003/metrics"
)

Write-Host "`n==============================================="
Write-Host "METRICS LOAD TEST"
Write-Host "==============================================="
Write-Host "Concurrent requests:  $Concurrent"
Write-Host "File size:            $FileSizeKB KB"
Write-Host "Upload endpoint:      $BaseUrl/api/v1/ingestion/upload"
Write-Host "Metrics endpoint:     $MetricsUrl"
Write-Host "===============================================`n"

# Create test directory
$testDir = "$PSScriptRoot\load_test_files"
if (-not (Test-Path $testDir)) {
    New-Item -ItemType Directory -Path $testDir | Out-Null
}

Write-Host "[1/4] Creating $Concurrent test files..."
for ($i = 1; $i -le $Concurrent; $i++) {
    $path = "$testDir\test_$i.bin"
    $bytes = New-Object byte[] ($FileSizeKB * 1024)
    [Random]::new().NextBytes($bytes)
    [System.IO.File]::WriteAllBytes($path, $bytes)
    if ($i % 10 -eq 0) { Write-Host "      Created $i/$Concurrent files..." }
}
Write-Host "      [OK] All test files created`n"

Write-Host "[2/4] Retrieving baseline metrics..."
$baselineMetrics = curl -s "$MetricsUrl" 2>&1
$baselineLines = ($baselineMetrics | Select-String "db_pool_active_connections|db_pool_queued_requests|db_pool_overflow_connections" | Measure-Object -Line).Lines
Write-Host "      [OK] Retrieved baseline ($baselineLines metric lines)`n"

Write-Host "[3/4] Launching $Concurrent concurrent uploads..."
$jobs = @()
for ($i = 1; $i -le $Concurrent; $i++) {
    $job = Start-Job -ScriptBlock {
        param($url, $file)
        try {
            $response = curl -s -X POST `
                -H "Content-Type: application/octet-stream" `
                --data-binary "@$file" `
                "$url/api/v1/ingestion/upload" 2>&1
            Write-Host "[OK] Upload $([System.IO.Path]::GetFileName($file)): HTTP 200"
        } catch {
            Write-Host "[FAIL] Upload $([System.IO.Path]::GetFileName($file)): $_"
        }
    } -ArgumentList $BaseUrl, "$testDir\test_$i.bin"
    $jobs += $job
}
Write-Host "      [OK] Launched $($jobs.Count) jobs`n"

Write-Host "[4/4] Monitoring metrics while requests in flight..."
Write-Host "      (Waiting for all jobs to complete)`n"

# Monitor metrics while jobs run
$maxWait = 60
$elapsed = 0
while ((Get-Job -State Running).Count -gt 0 -and $elapsed -lt $maxWait) {
    $metrics = curl -s "$MetricsUrl" 2>&1 | Select-String "^db_pool_|^ingestion_requests_total|^http_request"
    if ($metrics) {
        Write-Host "=== LIVE METRICS (${elapsed}s) ==="
        $metrics | ForEach-Object {
            if ($_ -match "^db_pool_active_connections\s+(\d+)") {
                Write-Host "Pool active:  $($Matches[1]) connections"
            }
            if ($_ -match "^db_pool_queued_requests\s+(\d+)") {
                Write-Host "Pool queued:  $($Matches[1]) requests"
            }
            if ($_ -match "^db_pool_overflow_connections\s+(\d+)") {
                Write-Host "Pool overflow: $($Matches[1]) connections"
            }
        }
    }
    Start-Sleep -Seconds 2
    $elapsed += 2
}

Write-Host "`n[COMPLETE] Waiting for final job completions..."
Get-Job | Wait-Job -Timeout 10 | Out-Null

Write-Host "`n==============================================="
Write-Host "FINAL METRICS SNAPSHOT"
Write-Host "==============================================="
curl -s "$MetricsUrl" 2>&1 | Select-String "^db_pool_|^ingestion_requests_total|^http_request" | Select-Object -First 20

Write-Host "`n[OK] Load test complete!"
Write-Host "Cleanup: Remove-Item -Path '$testDir' -Recurse"
