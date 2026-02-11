#!/usr/bin/env pwsh
<#
.SYNOPSIS
HCCVN-AI STRICT GOVERNANCE VERIFICATION RUNNER
Executes all governance checks with zero assumptions

.DESCRIPTION
Runs 7 verification steps:
- STEP 0: Workspace discovery
- STEP 1: Database governance (no passwords, JWT-only)
- STEP 2: Security audit (no ML libraries)
- STEP 3: Frontend-backend contract
- STEP 4: E2E flow simulation
- STEP 5: Docker build verification
- STEP 6: Health check verification

Exits with code 1 if any step fails.
#>

$ErrorActionPreference = "Stop"
$env:PYTHONIOENCODING = 'utf-8'  # Force UTF-8 for Python output

Write-Host "=" * 79 -ForegroundColor Cyan
Write-Host "HCCVN-AI GOVERNANCE PIPELINE START" -ForegroundColor Cyan
Write-Host "Execution Date: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')" -ForegroundColor Gray
Write-Host "=" * 79 -ForegroundColor Cyan
Write-Host ""

$steps = @(
    "step0_discovery.py",
    "step1_db_governance.py",
    "step2_security_audit.py",
    "step3_contract_check.py",
    "step4_e2e_simulation.py",
    "step5_docker_verify.py",
    "step6_health.py"
)

$stepNum = 0
foreach ($step in $steps) {
    Write-Host "[$stepNum/7] Running $step" -ForegroundColor Yellow
    
    python "tools/$step"
    
    if ($LASTEXITCODE -ne 0) {
        Write-Host ""
        Write-Host "❌ FAILED at $step" -ForegroundColor Red
        Write-Host "=" * 79 -ForegroundColor Red
        exit 1
    }
    
    Write-Host ""
    $stepNum++
}

Write-Host "=" * 79 -ForegroundColor Green
Write-Host "ALL GOVERNANCE STEPS PASSED — PRODUCTION READY ✅" -ForegroundColor Green
Write-Host "=" * 79 -ForegroundColor Green
exit 0
