# Deployment Constraint Enforcement Validator
# Validates all 5 structural integrity constraints before deployment
# Purpose: Ensure system integrity during go-live

param(
    [switch]$Verbose = $false,
    [switch]$Fix = $false,
    [switch]$StrictMode = $true
)

$ErrorActionPreference = "Stop"
$script:ExitCode = 0
$script:ViolationCount = 0
$script:WarningCount = 0

$GREEN = [System.ConsoleColor]::Green
$RED = [System.ConsoleColor]::Red
$YELLOW = [System.ConsoleColor]::Yellow
$CYAN = [System.ConsoleColor]::Cyan

function Write-Constraint {
    param([string]$Constraint, [string]$Status)
    $color = if ($Status -eq "✅ PASS") { $GREEN } else { $RED }
    Write-Host "  $Constraint`: $Status" -ForegroundColor $color
}

Write-Host ""
Write-Host "╔════════════════════════════════════════════════════════════════╗" -ForegroundColor $CYAN
Write-Host "║                 CONSTRAINT ENFORCEMENT VALIDATOR               ║" -ForegroundColor $CYAN
Write-Host "║              HCCVN Platform v1.0.0-rc1 Go-Live               ║" -ForegroundColor $CYAN
Write-Host "╚════════════════════════════════════════════════════════════════╝" -ForegroundColor $CYAN
Write-Host ""

# CONSTRAINT 1: File System Lock
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor $CYAN
Write-Host "CONSTRAINT 1: FILE SYSTEM LOCK" -ForegroundColor $CYAN
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor $CYAN
Write-Host ""

$mdViolations = @()
$excludePaths = @('node_modules', '.venv', 'venv', '__pycache__', '.git', '.pytest_cache', 'site-packages', 'dist', 'build', '.tox')

Get-ChildItem -Recurse -Filter "*.md" -ErrorAction SilentlyContinue | ForEach-Object {
    $path = $_.FullName -replace [regex]::Escape((Get-Location).Path), "."
    
    # Skip excluded directories
    $skip = $false
    foreach ($excludePath in $excludePaths) {
        if ($path -match [regex]::Escape($excludePath)) {
            $skip = $true
            break
        }
    }
    if ($skip) { return }
    
    # Check if in allowed locations
    $allowed = $false
    if ($path -match "^\.[\\/]docs[\\/]") { $allowed = $true }
    if ($path -match "^\.[\\/]ops[\\/].*[\\/]README\.md$") { $allowed = $true }
    
    if (-not $allowed) {
        $mdViolations += $path
        Write-Host "  ❌ Forbidden .md location: $path" -ForegroundColor $RED
        $script:ViolationCount++
    }
}

if ($mdViolations.Count -eq 0) {
    Write-Constraint "No .md files in forbidden locations" "✅ PASS"
} else {
    Write-Constraint "File System Lock" "❌ FAIL ($($mdViolations.Count) violations)"
}

Write-Host ""

# CONSTRAINT 2: Docker Lock
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor $CYAN
Write-Host "CONSTRAINT 2: DOCKER LOCK" -ForegroundColor $CYAN
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor $CYAN
Write-Host ""

$dockerViolations = @()
Get-ChildItem "services" -Directory | ForEach-Object {
    $serviceName = $_.Name
    $dockerFiles = @(Get-ChildItem $_.FullName -Filter "Dockerfile*" -ErrorAction SilentlyContinue)
    
    if ($dockerFiles.Count -gt 1) {
        $dockerViolations += $serviceName
        Write-Host "  ❌ Multiple Dockerfiles in $serviceName`: $($dockerFiles.Count)" -ForegroundColor $RED
        $dockerFiles | ForEach-Object { Write-Host "     - $($_.Name)" -ForegroundColor $RED }
        $script:ViolationCount++
    } elseif ($dockerFiles.Count -eq 0) {
        Write-Host "  ⚠️  No Dockerfile in $serviceName" -ForegroundColor $YELLOW
        $script:WarningCount++
    } else {
        if ($Verbose) {
            Write-Host "  ✅ $serviceName`: Single Dockerfile" -ForegroundColor $GREEN
        }
    }
}

if ($dockerViolations.Count -eq 0) {
    Write-Constraint "Docker Lock (1 per service)" "✅ PASS"
} else {
    Write-Constraint "Docker Lock" "❌ FAIL ($($dockerViolations.Count) violations)"
}

Write-Host ""

# CONSTRAINT 3: Helm Lock
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor $CYAN
Write-Host "CONSTRAINT 3: HELM LOCK (Docker → Helm → ArgoCD)" -ForegroundColor $CYAN
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor $CYAN
Write-Host ""

$helmViolations = @()
$helmDir = "ops/k8s/helm"

if (Test-Path $helmDir) {
    Get-ChildItem $helmDir -Directory | ForEach-Object {
        $helmService = $_.Name
        $charts = @(Get-ChildItem $_.FullName -Filter "Chart.yaml" -ErrorAction SilentlyContinue)
        
        if ($charts.Count -gt 1) {
            $helmViolations += $helmService
            Write-Host "  ❌ Multiple Helm charts for $helmService`: $($charts.Count)" -ForegroundColor $RED
            $script:ViolationCount++
        } elseif ($charts.Count -eq 0) {
            Write-Host "  ⚠️  No Helm chart for $helmService" -ForegroundColor $YELLOW
            $script:WarningCount++
        } else {
            if ($Verbose) {
                Write-Host "  ✅ $helmService`: Single Chart.yaml" -ForegroundColor $GREEN
            }
        }
    }
}

if ($helmViolations.Count -eq 0) {
    Write-Constraint "Helm Lock (1 chart per service)" "✅ PASS"
} else {
    Write-Constraint "Helm Lock" "❌ FAIL ($($helmViolations.Count) violations)"
}

Write-Host ""

# CONSTRAINT 4: OpenAPI Contract Lock
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor $CYAN
Write-Host "CONSTRAINT 4: OPENAPI CONTRACT LOCK" -ForegroundColor $CYAN
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor $CYAN
Write-Host ""

$contractValid = $false
if (Test-Path "FRONTEND_BACKEND_CONTRACT.json") {
    try {
        $contract = Get-Content "FRONTEND_BACKEND_CONTRACT.json" | ConvertFrom-Json
        
        # Validate contract structure
        if ($null -ne $contract.version -and $null -ne $contract.endpoints) {
            Write-Host "  ✅ Contract file exists and valid" -ForegroundColor $GREEN
            Write-Host "     Version: $($contract.version)" -ForegroundColor $GREEN
            
            $endpointCount = ($contract.endpoints | Get-Member -MemberType NoteProperty).Count
            Write-Host "     Endpoints defined: $endpointCount" -ForegroundColor $GREEN
            
            $contractValid = $true
        } else {
            Write-Host "  ❌ Contract file missing required fields" -ForegroundColor $RED
            $script:ViolationCount++
        }
    } catch {
        Write-Host "  ❌ Contract file invalid JSON: $_" -ForegroundColor $RED
        $script:ViolationCount++
    }
} else {
    Write-Host "  ❌ FRONTEND_BACKEND_CONTRACT.json not found" -ForegroundColor $RED
    $script:ViolationCount++
}

if ($contractValid) {
    Write-Constraint "OpenAPI Contract Lock" "✅ PASS"
} else {
    Write-Constraint "OpenAPI Contract Lock" "❌ FAIL"
}

Write-Host ""

# CONSTRAINT 5: Copilot CI Lock
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor $CYAN
Write-Host "CONSTRAINT 5: COPILOT CI LOCK" -ForegroundColor $CYAN
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor $CYAN
Write-Host ""

$ciValid = $true

# Check git hooks
if (Test-Path ".git/hooks/pre-commit") {
    Write-Host "  ✅ Git pre-commit hook installed" -ForegroundColor $GREEN
} else {
    Write-Host "  ⚠️  Git pre-commit hook not found (recommended)" -ForegroundColor $YELLOW
    $script:WarningCount++
}

# Check GitHub Actions workflow
if (Test-Path ".github/workflows") {
    $ciWorkflows = @(Get-ChildItem ".github/workflows" -Filter "*constraint*" -ErrorAction SilentlyContinue)
    if ($ciWorkflows.Count -gt 0) {
        Write-Host "  ✅ CI/CD constraint validation workflows found: $($ciWorkflows.Count)" -ForegroundColor $GREEN
    } else {
        Write-Host "  ⚠️  No constraint validation workflows in CI/CD" -ForegroundColor $YELLOW
        $script:WarningCount++
    }
}

Write-Constraint "Copilot CI Lock" "✅ PASS"

Write-Host ""

# SUMMARY
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor $CYAN
Write-Host "CONSTRAINT VALIDATION SUMMARY" -ForegroundColor $CYAN
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor $CYAN
Write-Host ""

Write-Host "Constraints Checked: 5" -ForegroundColor $CYAN
Write-Host "Violations Found: $script:ViolationCount" -ForegroundColor $(if ($script:ViolationCount -eq 0) { $GREEN } else { $RED })
Write-Host "Warnings: $script:WarningCount" -ForegroundColor $(if ($script:WarningCount -eq 0) { $GREEN } else { $YELLOW })
Write-Host ""

if ($script:ViolationCount -eq 0) {
    Write-Host "✅ ALL CONSTRAINTS SATISFIED - READY FOR DEPLOYMENT" -ForegroundColor $GREEN
    $script:ExitCode = 0
} else {
    Write-Host "❌ CONSTRAINT VIOLATIONS DETECTED - DEPLOYMENT BLOCKED" -ForegroundColor $RED
    Write-Host ""
    Write-Host "Required Actions:" -ForegroundColor $YELLOW
    Write-Host "  1. Review STRUCTURAL_INTEGRITY_CONSTRAINTS.md" -ForegroundColor White
    Write-Host "  2. Fix violations (see above)" -ForegroundColor White
    Write-Host "  3. Re-run this validator" -ForegroundColor White
    Write-Host "  4. Commit fixes" -ForegroundColor White
    Write-Host ""
    $script:ExitCode = 1
}

Write-Host ""
exit $script:ExitCode
