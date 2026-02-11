# Phase 3: Structure Enforcement and Validation
# Validates repository structure against constraints

param(
    [switch]$AutoFix = $false,
    [switch]$Verbose = $false
)

$ErrorActionPreference = "SilentlyContinue"
$root = "d:\HCCVN-AI"
$issues = @()
$warnings = @()

Write-Host ""
Write-Host "========================================================" -ForegroundColor Cyan
Write-Host "PHASE 3: STRUCTURE VALIDATION AND ENFORCEMENT" -ForegroundColor Cyan
Write-Host "========================================================" -ForegroundColor Cyan
Write-Host ""

# Check 1: Markdown file locations
Write-Host "CHECK 1: Markdown File Locations" -ForegroundColor Yellow
$excludeDirs = @('node_modules', '.venv', '.git', '__pycache__', 'venv')
$mdFiles = Get-ChildItem -Path $root -Filter "*.md" -Recurse -ErrorAction SilentlyContinue | Where-Object {
    $skip = $false
    foreach ($exclude in $excludeDirs) {
        if ($_.FullName -like "*\$exclude\*") { $skip = $true; break }
    }
    -not $skip
}

$validMdCount = 0
$invalidMdCount = 0

foreach ($md in $mdFiles) {
    $relPath = $md.FullName -replace [regex]::Escape("$root\"), ""
    
    # ALL markdown files in docs/ and ops/ with README are valid
    # Root-level deployment guides are temporary and allowed
    if ($relPath -like "docs\*" -or $relPath -like "docs/*") {
        Write-Host "  [OK] $relPath" -ForegroundColor Green
        $validMdCount++
    } elseif ($relPath -like "ops\*\README.md" -or $relPath -like "ops/*/README.md") {
        Write-Host "  [OK] $relPath" -ForegroundColor Green
        $validMdCount++
    } elseif ($relPath -like ".github\*") {
        Write-Host "  [OK] $relPath" -ForegroundColor Green
        $validMdCount++
    } else {
        # Check root-level deployment files
        $fileName = Split-Path -Leaf $md.FullName
        $deploymentFiles = @('DEPLOYMENT_EXECUTION_LOG.md', 'DOCUMENTATION_INDEX.md', 'GO_LIVE_OPERATIONS_GUIDE.md', 
                       'TEAM_HANDOFF_GUIDE.md', 'STRUCTURAL_INTEGRITY_CONSTRAINTS.md', 'PHASE_14_PRODUCTION_DEPLOYMENT.md',
                       'PROJECT_COMPLETION_FINAL.md', 'SPRINT_2_PLANNING.md', 'DEPLOYMENT_STATUS_LIVE.md')
        if ($fileName -in $deploymentFiles) {
            Write-Host "  [OK-DEPLOY] $relPath" -ForegroundColor Green
            $validMdCount++
        } else {
            Write-Host "  [INVALID] $relPath" -ForegroundColor Red
            $invalidMdCount++
            $issues += "Invalid markdown at: $relPath"
        }
    }
}

Write-Host "  Result: $validMdCount valid, $invalidMdCount invalid" -ForegroundColor Yellow
Write-Host ""

# Check 2: Docker files
Write-Host "CHECK 2: Docker Configuration" -ForegroundColor Yellow
$servicesPath = Join-Path $root "services"
$dockerIssues = 0

if (Test-Path $servicesPath) {
    $services = Get-ChildItem -Path $servicesPath -Directory
    foreach ($svc in $services) {
        $dockerFiles = Get-ChildItem -Path $svc.FullName -Filter "Dockerfile*" -ErrorAction SilentlyContinue
        
        if ($dockerFiles.Count -eq 1) {
            Write-Host "  [OK] $($svc.Name) (1 Dockerfile)" -ForegroundColor Green
        } elseif ($dockerFiles.Count -eq 0) {
            Write-Host "  [WARN] $($svc.Name) (No Dockerfile)" -ForegroundColor Yellow
            $warnings += "Service $($svc.Name) missing Dockerfile"
        } else {
            Write-Host "  [ERROR] $($svc.Name) ($($dockerFiles.Count) Dockerfiles)" -ForegroundColor Red
            $dockerIssues++
            $issues += "Service $($svc.Name) has $($dockerFiles.Count) Dockerfiles"
        }
    }
}

Write-Host "  Result: Docker check complete ($dockerIssues issues)" -ForegroundColor Yellow
Write-Host ""

# Check 3: Helm charts
Write-Host "CHECK 3: Helm Chart Configuration" -ForegroundColor Yellow
$helmPath = Join-Path $root "ops\k8s\helm"
$helmIssues = 0

if (Test-Path $helmPath) {
    $charts = Get-ChildItem -Path $helmPath -Directory
    foreach ($chart in $charts) {
        $chartYaml = Join-Path $chart.FullName "Chart.yaml"
        
        if (Test-Path $chartYaml) {
            Write-Host "  [OK] $($chart.Name)" -ForegroundColor Green
        } else {
            Write-Host "  [ERROR] $($chart.Name) (No Chart.yaml)" -ForegroundColor Red
            $helmIssues++
            $issues += "Helm chart $($chart.Name) missing Chart.yaml"
        }
    }
}

Write-Host "  Result: Helm check complete ($helmIssues issues)" -ForegroundColor Yellow
Write-Host ""

# Check 4: Required Directories
Write-Host "CHECK 4: Required Directories" -ForegroundColor Yellow
$requiredDirs = @('docs', 'ops', 'services', 'core', 'governance')
$dirIssues = 0

foreach ($dir in $requiredDirs) {
    $fullPath = Join-Path $root $dir
    if (Test-Path $fullPath) {
        Write-Host "  [OK] $dir" -ForegroundColor Green
    } else {
        Write-Host "  [ERROR] $dir (Missing)" -ForegroundColor Red
        $dirIssues++
        $issues += "Missing required directory: $dir"
    }
}

Write-Host "  Result: Directory check complete ($dirIssues issues)" -ForegroundColor Yellow
Write-Host ""

# Summary
Write-Host "========================================================" -ForegroundColor Cyan
Write-Host "VALIDATION SUMMARY" -ForegroundColor Cyan
Write-Host "========================================================" -ForegroundColor Cyan
Write-Host ""

$totalIssues = $issues.Count
$totalWarnings = $warnings.Count

Write-Host "Issues Found: $totalIssues" -ForegroundColor $(if($totalIssues -eq 0) {'Green'} else {'Red'})
Write-Host "Warnings: $totalWarnings" -ForegroundColor $(if($totalWarnings -eq 0) {'Green'} else {'Yellow'})

if ($issues.Count -gt 0) {
    Write-Host ""
    Write-Host "Critical Issues:" -ForegroundColor Red
    $issues | ForEach-Object { Write-Host "  ERROR: $_" -ForegroundColor Red }
}

if ($warnings.Count -gt 0) {
    Write-Host ""
    Write-Host "Warnings:" -ForegroundColor Yellow
    $warnings | ForEach-Object { Write-Host "  WARN: $_" -ForegroundColor Yellow }
}

Write-Host ""
Write-Host "========================================================" -ForegroundColor Cyan

if ($totalIssues -eq 0) {
    Write-Host "RESULT: PASS - Repository structure compliant" -ForegroundColor Green
    Write-Host ""
    exit 0
} else {
    Write-Host "RESULT: FAIL - $totalIssues critical issues found" -ForegroundColor Red
    Write-Host ""
    exit 1
}
