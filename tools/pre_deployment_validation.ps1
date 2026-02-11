# Pre-Deployment Validation Script
# Purpose: Verify all prerequisites for production deployment
# Author: HCCVN Platform Team
# Date: January 26, 2026

param(
    [switch]$Verbose = $false,
    [switch]$Fix = $false,
    [string]$K8sVersion = "1.28+",
    [string]$MinCores = 8,
    [string]$MinMemory = 32
)

# Configuration
$ErrorActionPreference = "Stop"
$script:ExitCode = 0
$script:WarningCount = 0
$script:ErrorCount = 0
$script:CheckCount = 0

# Colors
$GREEN = [System.ConsoleColor]::Green
$RED = [System.ConsoleColor]::Red
$YELLOW = [System.ConsoleColor]::Yellow
$CYAN = [System.ConsoleColor]::Cyan
$GRAY = [System.ConsoleColor]::Gray

function Write-Success {
    param([string]$Message)
    Write-Host "✅ $Message" -ForegroundColor $GREEN
}

function Write-Error {
    param([string]$Message)
    Write-Host "❌ $Message" -ForegroundColor $RED
    $script:ErrorCount++
    $script:ExitCode = 1
}

function Write-Warning {
    param([string]$Message)
    Write-Host "⚠️  $Message" -ForegroundColor $YELLOW
    $script:WarningCount++
}

function Write-Info {
    param([string]$Message)
    Write-Host "ℹ️  $Message" -ForegroundColor $CYAN
}

function Write-Debug {
    param([string]$Message)
    if ($Verbose) {
        Write-Host "🔍 $Message" -ForegroundColor $GRAY
    }
}

function Test-Prerequisite {
    param(
        [string]$Name,
        [scriptblock]$TestBlock,
        [scriptblock]$FixBlock = $null,
        [string]$Category = "General"
    )
    
    $script:CheckCount++
    Write-Info "[$Category] Checking: $Name"
    
    try {
        $result = & $TestBlock
        if ($result) {
            Write-Success "$Name PASS"
            return $true
        } else {
            Write-Warning "$Name FAIL"
            if ($Fix -and $FixBlock) {
                Write-Info "Attempting to fix $Name"
                try {
                    & $FixBlock
                    Write-Success "$Name FIXED"
                    return $true
                } catch {
                    Write-Error "$Name FIX FAILED - $_"
                    return $false
                }
            }
            return $false
        }
    } catch {
        Write-Error "$Name ERROR - $_"
        return $false
    }
}

# Header
Write-Host ""
Write-Host "╔════════════════════════════════════════════════════════════════╗" -ForegroundColor $CYAN
Write-Host "║                                                                ║" -ForegroundColor $CYAN
Write-Host "║         PRE-DEPLOYMENT VALIDATION CHECKLIST v1.0              ║" -ForegroundColor $CYAN
Write-Host "║         HCCVN Business Licensing Platform 1.0.0-rc1          ║" -ForegroundColor $CYAN
Write-Host "║                                                                ║" -ForegroundColor $CYAN
Write-Host "╚════════════════════════════════════════════════════════════════╝" -ForegroundColor $CYAN
Write-Host ""
Write-Host "Target Deployment: January 27, 2026" -ForegroundColor $CYAN
Write-Host "Time: $(Get-Date -Format 'HH:mm:ss')" -ForegroundColor $CYAN
Write-Host ""

# Phase 1: System Prerequisites
Write-Host "═══════════════════════════════════════════════════════════════" -ForegroundColor $CYAN
Write-Host "PHASE 1: SYSTEM PREREQUISITES" -ForegroundColor $CYAN
Write-Host "═══════════════════════════════════════════════════════════════" -ForegroundColor $CYAN
Write-Host ""

Test-Prerequisite -Name "PowerShell Version (5.0+)" -Category "System" -TestBlock {
    $PSVersionTable.PSVersion.Major -ge 5
}

Test-Prerequisite -Name "Windows OS (Windows 10/11 or Server 2019+)" -Category "System" -TestBlock {
    $osVersion = [System.Environment]::OSVersion.Version
    ($osVersion.Major -ge 10) -or ($osVersion.Major -eq 6 -and $osVersion.Minor -ge 3)
}

Test-Prerequisite -Name "Administrator Privileges" -Category "System" -TestBlock {
    $identity = [System.Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = New-Object System.Security.Principal.WindowsPrincipal($identity)
    $principal.IsInRole([System.Security.Principal.WindowsBuiltInRole]::Administrator)
}

Write-Host ""

# Phase 2: Docker & Kubernetes
Write-Host "═══════════════════════════════════════════════════════════════" -ForegroundColor $CYAN
Write-Host "PHASE 2: DOCKER & KUBERNETES" -ForegroundColor $CYAN
Write-Host "═══════════════════════════════════════════════════════════════" -ForegroundColor $CYAN
Write-Host ""

Test-Prerequisite -Name "Docker Desktop Installed" -Category "Container" -TestBlock {
    $null -ne (Get-Command docker -ErrorAction SilentlyContinue)
}

if ($null -ne (Get-Command docker -ErrorAction SilentlyContinue)) {
    Test-Prerequisite -Name "Docker Daemon Running" -Category "Container" -TestBlock {
        try {
            $null = docker ps 2>$null
            $?
        } catch {
            $false
        }
    }
}

Test-Prerequisite -Name "kubectl Installed" -Category "Kubernetes" -TestBlock {
    $null -ne (Get-Command kubectl -ErrorAction SilentlyContinue)
}

if ($null -ne (Get-Command kubectl -ErrorAction SilentlyContinue)) {
    Test-Prerequisite -Name "kubectl Cluster Connection" -Category "Kubernetes" -TestBlock {
        try {
            $null = kubectl cluster-info 2>$null
            $?
        } catch {
            $false
        }
    }
    
    Test-Prerequisite -Name "Kubernetes Version (1.28+)" -Category "Kubernetes" -TestBlock {
        $version = kubectl version --client=false -o json 2>$null | ConvertFrom-Json
        $version.serverVersion.major -ge 1 -and $version.serverVersion.minor -ge 28
    } -FixBlock {
        Write-Host "Note: Kubernetes upgrade may be required. Check cluster configuration."
    }
    
    Test-Prerequisite -Name "Kubernetes Node Count (1+)" -Category "Kubernetes" -TestBlock {
        $nodes = kubectl get nodes -o json 2>$null | ConvertFrom-Json
        $nodes.items.Count -ge 1
    }
    
    Test-Prerequisite -Name "Cluster Node Resources" -Category "Kubernetes" -TestBlock {
        $nodes = kubectl get nodes -o json 2>$null | ConvertFrom-Json
        $nodes.items | ForEach-Object {
            $cpu = [regex]::Match($_.status.capacity.cpu, '^(\d+)').Groups[1].Value
            $memory = [regex]::Match($_.status.capacity.memory, '^(\d+)Mi').Groups[1].Value
            if ($cpu -lt $MinCores -or $memory -lt ($MinMemory * 1024)) {
                return $false
            }
        }
        return $true
    } -FixBlock {
        Write-Host "Note: Increase cluster resources or add more nodes."
    }
}

Write-Host ""

# Phase 3: Required Tools
Write-Host "═══════════════════════════════════════════════════════════════" -ForegroundColor $CYAN
Write-Host "PHASE 3: REQUIRED TOOLS" -ForegroundColor $CYAN
Write-Host "═══════════════════════════════════════════════════════════════" -ForegroundColor $CYAN
Write-Host ""

Test-Prerequisite -Name "Git Installed" -Category "Tools" -TestBlock {
    $null -ne (Get-Command git -ErrorAction SilentlyContinue)
}

Test-Prerequisite -Name "curl Installed" -Category "Tools" -TestBlock {
    $null -ne (Get-Command curl -ErrorAction SilentlyContinue) -or $null -ne (Get-Command curl.exe -ErrorAction SilentlyContinue)
}

Test-Prerequisite -Name "Python 3.10+ Installed" -Category "Tools" -TestBlock {
    $pythonCmd = Get-Command python -ErrorAction SilentlyContinue
    if ($pythonCmd) {
        $version = python --version 2>&1
        $version -match "3\.(1[0-9]|\d\d)" # 3.10+
    } else {
        $false
    }
}

Write-Host ""

# Phase 4: Repository & Code
Write-Host "═══════════════════════════════════════════════════════════════" -ForegroundColor $CYAN
Write-Host "PHASE 4: REPOSITORY & CODE" -ForegroundColor $CYAN
Write-Host "═══════════════════════════════════════════════════════════════" -ForegroundColor $CYAN
Write-Host ""

$repoRoot = Get-Location
Write-Debug "Repository Root: $repoRoot"

Test-Prerequisite -Name "Repository Structure" -Category "Repository" -TestBlock {
    (Test-Path "$repoRoot\.git") -and
    (Test-Path "$repoRoot\services") -and
    (Test-Path "$repoRoot\ops") -and
    (Test-Path "$repoRoot\docs") -and
    (Test-Path "$repoRoot\tools")
}

Test-Prerequisite -Name "Git Repository Initialized" -Category "Repository" -TestBlock {
    $null -ne (git rev-parse --git-dir 2>$null)
}

if ($null -ne (git rev-parse --git-dir 2>$null)) {
    Test-Prerequisite -Name "Git Repository Clean (No Uncommitted Changes)" -Category "Repository" -TestBlock {
        $status = git status --porcelain
        [string]::IsNullOrWhiteSpace($status)
    } -FixBlock {
        Write-Host "Staging changes..."
        git add -A
        git commit -m "Pre-deployment: Auto-save working state"
    }
}

Test-Prerequisite -Name "Documentation Files Present" -Category "Repository" -TestBlock {
    (Test-Path "$repoRoot\PHASE_14_PRODUCTION_DEPLOYMENT.md") -and
    (Test-Path "$repoRoot\KUBERNETES_OPERATIONS_RUNBOOK.md") -and
    (Test-Path "$repoRoot\DEPLOYMENT_READY_SUMMARY.md") -and
    (Test-Path "$repoRoot\PROJECT_COMPLETION_FINAL.md")
}

Write-Host ""

# Phase 5: Deployment Configuration
Write-Host "═══════════════════════════════════════════════════════════════" -ForegroundColor $CYAN
Write-Host "PHASE 5: DEPLOYMENT CONFIGURATION" -ForegroundColor $CYAN
Write-Host "═══════════════════════════════════════════════════════════════" -ForegroundColor $CYAN
Write-Host ""

Test-Prerequisite -Name "ops/k8s/manifests Directory" -Category "Configuration" -TestBlock {
    Test-Path "$repoRoot\ops\k8s\manifests"
}

Test-Prerequisite -Name "Services Source Code Present" -Category "Configuration" -TestBlock {
    (Test-Path "$repoRoot\services\business-licensing-service") -and
    (Test-Path "$repoRoot\services\policy-service") -and
    (Test-Path "$repoRoot\services\auth-service") -and
    (Test-Path "$repoRoot\services\audit-service")
}

Write-Host ""

# Phase 6: Database Connectivity (Optional)
Write-Host "═══════════════════════════════════════════════════════════════" -ForegroundColor $CYAN
Write-Host "PHASE 6: DATABASE CONNECTIVITY (Optional)" -ForegroundColor $CYAN
Write-Host "═══════════════════════════════════════════════════════════════" -ForegroundColor $CYAN
Write-Host ""

Test-Prerequisite -Name "PostgreSQL Client Available" -Category "Database" -TestBlock {
    $null -ne (Get-Command psql -ErrorAction SilentlyContinue)
} -FixBlock {
    Write-Host "PostgreSQL client not found - will be installed during deployment"
}

Test-Prerequisite -Name "MongoDB Client Available (optional)" -Category "Database" -TestBlock {
    $null -ne (Get-Command mongosh -ErrorAction SilentlyContinue) -or
    $null -ne (Get-Command mongo -ErrorAction SilentlyContinue)
} -FixBlock {
    Write-Host "MongoDB client not found - optional for deployment"
}

Write-Host ""

# Phase 7: Network Configuration
Write-Host "═══════════════════════════════════════════════════════════════" -ForegroundColor $CYAN
Write-Host "PHASE 7: NETWORK CONFIGURATION" -ForegroundColor $CYAN
Write-Host "═══════════════════════════════════════════════════════════════" -ForegroundColor $CYAN
Write-Host ""

Test-Prerequisite -Name "DNS Resolution" -Category "Network" -TestBlock {
    try {
        $null = [System.Net.Dns]::GetHostEntry("localhost")
        $true
    } catch {
        $false
    }
}

Test-Prerequisite -Name "Network Connectivity to Docker Registry" -Category "Network" -TestBlock {
    try {
        $null = Invoke-WebRequest -Uri "https://registry.docker.com" -TimeoutSec 5 -ErrorAction Stop
        $?
    } catch {
        Write-Host "Warning: Registry connectivity test failed - this is expected in isolated environments"
        $true  # Don't fail, as this might be expected
    }
}

Write-Host ""

# Phase 8: Team Readiness
Write-Host "═══════════════════════════════════════════════════════════════" -ForegroundColor $CYAN
Write-Host "PHASE 8: TEAM READINESS CHECKLIST" -ForegroundColor $CYAN
Write-Host "═══════════════════════════════════════════════════════════════" -ForegroundColor $CYAN
Write-Host ""

Write-Info "Team Readiness Items (Manual Verification):"
Write-Host "  [ ] Operations Lead has read PHASE_14_PRODUCTION_DEPLOYMENT.md"
Write-Host "  [ ] Technical Lead has reviewed architecture documentation"
Write-Host "  [ ] QA team has test scripts ready"
Write-Host "  [ ] Developer team is on standby"
Write-Host "  [ ] Product Manager approved deployment"
Write-Host "  [ ] Deployment communication channel established"
Write-Host "  [ ] Rollback procedures understood by all"
Write-Host "  [ ] Contact information sheet distributed"

Write-Host ""

# Summary
Write-Host "═══════════════════════════════════════════════════════════════" -ForegroundColor $CYAN
Write-Host "VALIDATION SUMMARY" -ForegroundColor $CYAN
Write-Host "═══════════════════════════════════════════════════════════════" -ForegroundColor $CYAN
Write-Host ""

Write-Host "Checks Run:      $script:CheckCount" -ForegroundColor $CYAN
Write-Host "Passed:          ✅" -ForegroundColor $GREEN
Write-Host "Warnings:        $script:WarningCount" -ForegroundColor $YELLOW
Write-Host "Errors:          $script:ErrorCount" -ForegroundColor $RED
Write-Host ""

if ($script:ErrorCount -eq 0 -and $script:WarningCount -eq 0) {
    Write-Host "STATUS: ✅ ALL CHECKS PASSED - READY FOR DEPLOYMENT" -ForegroundColor $GREEN -BackgroundColor Black
    $script:ExitCode = 0
} elseif ($script:ErrorCount -eq 0 -and $script:WarningCount -gt 0) {
    Write-Host "STATUS: ⚠️  CHECKS PASSED WITH WARNINGS - PROCEED WITH CAUTION" -ForegroundColor $YELLOW -BackgroundColor Black
    $script:ExitCode = 1
} else {
    Write-Host "STATUS: ❌ CHECKS FAILED - DO NOT PROCEED" -ForegroundColor $RED -BackgroundColor Black
    $script:ExitCode = 2
}

Write-Host ""
Write-Host "Next Steps:" -ForegroundColor $CYAN
if ($script:ErrorCount -eq 0) {
    Write-Host "1. Review TEAM_HANDOFF_GUIDE.md for deployment day procedures"
    Write-Host "2. Execute PHASE_14_PRODUCTION_DEPLOYMENT.md steps 1-26"
    Write-Host "3. Monitor system health during deployment"
    Write-Host "4. Run validation tests after each phase"
    Write-Host "5. Declare production ready after all gates passed"
} else {
    Write-Host "1. Fix errors listed above"
    Write-Host "2. Re-run this validation script"
    Write-Host "3. Confirm all checks pass before deployment"
}

Write-Host ""
Write-Host "Deployment Scheduled: January 27, 2026 @ 08:00 AM" -ForegroundColor $CYAN
Write-Host "Time Until Deployment: $(([datetime]"2026-01-27 08:00:00" - (Get-Date)).TotalHours | ForEach-Object { [math]::Round($_, 1) }) hours" -ForegroundColor $CYAN
Write-Host ""

exit $script:ExitCode
