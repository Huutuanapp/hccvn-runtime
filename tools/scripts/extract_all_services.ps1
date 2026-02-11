"""
File: scripts/extract_all_services.ps1
Purpose: Extract OpenAPI from all services with proper environment isolation
"""

$services = @(
    "auth-service",
    "user-service",
    "business-licensing-service",
    "ai-procedure-service",
    "data-ingestion-service"
)

Write-Host "=" -ForegroundColor Cyan -NoNewline
Write-Host ("=" * 79) -ForegroundColor Cyan
Write-Host "EXTRACTING OPENAPI FROM ALL SERVICES" -ForegroundColor Cyan
Write-Host ("=" * 80) -ForegroundColor Cyan
Write-Host ""

$successCount = 0
$totalCount = $services.Count

foreach ($service in $services) {
    Write-Host "Extracting $service..." -ForegroundColor Yellow
    
    # Set minimal environment to avoid validation errors
    $env:ENV = "development"
    $env:DEBUG = "True"
    $env:PORT = "8000"
    
    # Run extraction in clean subprocess
    $result = & python scripts/extract_service_openapi.py $service 2>&1
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "  ✓ $service extracted" -ForegroundColor Green
        $successCount++
    } else {
        Write-Host "  ✗ $service failed" -ForegroundColor Red
        Write-Host "    Error: $($result | Select-Object -First 3)" -ForegroundColor DarkRed
    }
    
    # Clean up process
    Start-Sleep -Milliseconds 500
}

Write-Host ""
Write-Host "Extracted $successCount/$totalCount services" -ForegroundColor $(if ($successCount -eq $totalCount) { "Green" } else { "Yellow" })
Write-Host ""

if ($successCount -gt 0) {
    Write-Host "Running aggregation..." -ForegroundColor Yellow
    & python scripts/aggregate_openapi.py
}
