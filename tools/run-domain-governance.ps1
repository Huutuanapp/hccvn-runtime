# HCCVN-AI DOMAIN-SCOPED GOVERNANCE RUNNER
# PowerShell version with domain isolation
param(
    [Parameter(Mandatory=$false)]
    [ValidateSet("all", "user", "bls", "ai_procedure", "auth", "data_ingestion", "gateway", "frontend")]
    [string]$Domain = "all"
)

$env:PYTHONIOENCODING = 'utf-8'
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

$timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
Write-Host ("=" * 79)
Write-Host "HCCVN-AI DOMAIN-SCOPED GOVERNANCE RUNNER"
Write-Host "Domain: $Domain"
Write-Host "Execution Date: $timestamp"
Write-Host ("=" * 79)
Write-Host ""

$STEPS_PASSED = 0
$STEPS_TOTAL = 0

function Run-Step {
    param($StepNum, $Name, $ScriptPath)
    
    $STEPS_TOTAL++
    Write-Host "[$STEPS_PASSED/$STEPS_TOTAL] EXECUTING: $Name"
    Write-Host ("-" * 80)
    
    $output = & python $ScriptPath 2>&1 | Out-String
    Write-Host $output
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host ""
        Write-Host "✅ PASSED: $Name" -ForegroundColor Green
        Write-Host ""
        $script:STEPS_PASSED++
        return $true
    } else {
        Write-Host ""
        Write-Host "❌ FAILED: $Name" -ForegroundColor Red
        Write-Host ""
        return $false
    }
}

function Run-Domain-User {
    Write-Host "Running USER domain governance..." -ForegroundColor Cyan
    Write-Host ""
    
    if (-not (Run-Step 0 "COMMON: DISCOVERY" "governance\common\step0_discovery.py")) { return $false }
    if (-not (Run-Step 1 "USER: DB GOVERNANCE" "governance\user\step1_db.py")) { return $false }
    if (-not (Run-Step 2 "USER: SECURITY AUDIT" "governance\user\step2_security.py")) { return $false }
    if (-not (Run-Step 3 "USER: CONTRACT" "governance\user\step3_contract.py")) { return $false }
    if (-not (Run-Step 4 "USER: E2E FLOW" "governance\user\step4_e2e.py")) { return $false }
    if (-not (Run-Step 6 "COMMON: HEALTH CHECK" "governance\common\step6_health.py")) { return $false }
    
    return $true
}

function Run-Domain-BLS {
    Write-Host "Running BLS domain governance..." -ForegroundColor Cyan
    Write-Host ""
    
    if (-not (Run-Step 0 "COMMON: DISCOVERY" "governance\common\step0_discovery.py")) { return $false }
    if (-not (Run-Step 1 "BLS: DB GOVERNANCE (N/A)" "governance\bls\step1_db.py")) { return $false }
    if (-not (Run-Step 2 "BLS: CONTRACT" "governance\bls\step2_contract.py")) { return $false }
    if (-not (Run-Step 4 "BLS: E2E FLOW (NO ML)" "governance\bls\step4_e2e.py")) { return $false }
    if (-not (Run-Step 6 "COMMON: HEALTH CHECK" "governance\common\step6_health.py")) { return $false }
    
    return $true
}

function Run-Domain-AIProcedure {
    Write-Host "Running AI_PROCEDURE domain governance..." -ForegroundColor Cyan
    Write-Host ""
    
    if (-not (Run-Step 0 "COMMON: DISCOVERY" "governance\common\step0_discovery.py")) { return $false }
    if (-not (Run-Step 2 "AI_PROCEDURE: RULE-ONLY" "governance\ai_procedure\step2_rule_only.py")) { return $false }
    if (-not (Run-Step 3 "AI_PROCEDURE: NO INFERENCE" "governance\ai_procedure\step3_no_inference.py")) { return $false }
    if (-not (Run-Step 4 "AI_PROCEDURE: E2E FLOW" "governance\ai_procedure\step4_e2e.py")) { return $false }
    if (-not (Run-Step 6 "COMMON: HEALTH CHECK" "governance\common\step6_health.py")) { return $false }
    
    return $true
}

function Run-All-Domains {
    Write-Host "Running ALL domains governance..." -ForegroundColor Cyan
    Write-Host ""
    
    $domains = @("user", "bls", "ai_procedure")
    $all_passed = $true
    
    foreach ($d in $domains) {
        Write-Host ""
        Write-Host ("=" * 79) -ForegroundColor Yellow
        Write-Host "DOMAIN: $($d.ToUpper())" -ForegroundColor Yellow
        Write-Host ("=" * 79) -ForegroundColor Yellow
        Write-Host ""
        
        $result = switch ($d) {
            "user" { Run-Domain-User }
            "bls" { Run-Domain-BLS }
            "ai_procedure" { Run-Domain-AIProcedure }
        }
        
        if (-not $result) {
            Write-Host "❌ DOMAIN $($d.ToUpper()) FAILED" -ForegroundColor Red
            $all_passed = $false
        } else {
            Write-Host "✅ DOMAIN $($d.ToUpper()) PASSED" -ForegroundColor Green
        }
    }
    
    return $all_passed
}

# Execute based on domain
$result = switch ($Domain) {
    "user" { Run-Domain-User }
    "bls" { Run-Domain-BLS }
    "ai_procedure" { Run-Domain-AIProcedure }
    "all" { Run-All-Domains }
    default {
        Write-Host "❌ Invalid domain: $Domain" -ForegroundColor Red
        exit 1
    }
}

# Final report
Write-Host ""
Write-Host ("=" * 79)

if ($result) {
    Write-Host "DOMAIN $($Domain.ToUpper()) GOVERNANCE: PRODUCTION READY ✅" -ForegroundColor Green
    Write-Host ("=" * 79)
    exit 0
} else {
    Write-Host "DOMAIN $($Domain.ToUpper()) GOVERNANCE: FAILED ❌" -ForegroundColor Red
    Write-Host ("=" * 79)
    exit 1
}
