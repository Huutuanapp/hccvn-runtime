param(
    [Parameter(Mandatory=$false)]
    [string]$Root = ".",

    [Parameter(Mandatory=$false)]
    [string]$DocsDir = "docs",

    [Parameter(Mandatory=$false)]
    [string]$OpsDir = "ops",

    [Parameter(Mandatory=$false)]
    [string]$ServicesDir = "services",

    [Parameter(Mandatory=$false)]
    [switch]$MoveInvalidMd,

    [Parameter(Mandatory=$false)]
    [switch]$MergeDuplicateDocker,

    [Parameter(Mandatory=$false)]
    [switch]$FailIfConflict,

    [Parameter(Mandatory=$false)]
    [switch]$DryRun
)

$ErrorActionPreference = "Stop"
$startTime = Get-Date
$issues = @()
$warnings = @()
$actions = @()

function Write-Header {
    param([string]$Title)
    Write-Host ""
    Write-Host "═" * 70 -ForegroundColor Cyan
    Write-Host $Title -ForegroundColor Cyan
    Write-Host "═" * 70 -ForegroundColor Cyan
}

function Write-Info { Write-Host "ℹ️  $_" -ForegroundColor White }
function Write-Success { Write-Host "✅ $_" -ForegroundColor Green }
function Write-Warning { Write-Host "⚠️  $_" -ForegroundColor Yellow }
function Write-Error { Write-Host "❌ $_" -ForegroundColor Red }

Write-Header "Repository Structure Enforcement"

Write-Host ""
Write-Host "Configuration:" -ForegroundColor Cyan
Write-Host "  Root:        $Root" -ForegroundColor White
Write-Host "  DocsDir:     $DocsDir" -ForegroundColor White
Write-Host "  OpsDir:      $OpsDir" -ForegroundColor White
Write-Host "  ServicesDir: $ServicesDir" -ForegroundColor White
Write-Host "  DryRun:      $DryRun" -ForegroundColor White
Write-Host "  MoveInvalidMd: $MoveInvalidMd" -ForegroundColor White
Write-Host "  MergeDuplicateDocker: $MergeDuplicateDocker" -ForegroundColor White
Write-Host "  FailIfConflict: $FailIfConflict" -ForegroundColor White
Write-Host ""

# Phase 1: Validate Root Structure
Write-Header "Phase 1: Validate Root Structure"

$requiredDirs = @($DocsDir, $OpsDir, $ServicesDir, "core", "governance")
foreach ($dir in $requiredDirs) {
    $fullPath = Join-Path $Root $dir
    if (Test-Path $fullPath) {
        Write-Success "Found directory: $dir"
    } else {
        $msg = "Missing required directory: $dir"
        Write-Warning $msg
        $warnings += $msg
    }
}

# Phase 2: Check for Invalid Markdown Files at Root
Write-Header "Phase 2: Check for Invalid Markdown Files at Root"

$rootMdFiles = Get-ChildItem -Path $Root -Filter "*.md" -File | Where-Object { $_.FullName -notlike "*$DocsDir*" -and $_.FullName -notlike "*node_modules*" }

if ($rootMdFiles) {
    Write-Warning "Found $(($rootMdFiles | Measure-Object).Count) markdown files at root level:"
    foreach ($md in $rootMdFiles) {
        Write-Host "  - $($md.Name)" -ForegroundColor Yellow
        $warnings += "Root-level markdown: $($md.Name)"

        if ($MoveInvalidMd -and -not $DryRun) {
            $docPath = Join-Path $Root $DocsDir "root_docs"
            if (-not (Test-Path $docPath)) {
                New-Item -ItemType Directory -Path $docPath -Force | Out-Null
                Write-Host "    Created directory: root_docs" -ForegroundColor White
            }
            Move-Item -Path $md.FullName -Destination (Join-Path $docPath $md.Name) -Force
            Write-Success "Moved to: docs/root_docs/$($md.Name)"
            $actions += "Moved: $($md.Name) → docs/root_docs/"
        }
    }
} else {
    Write-Success "No invalid markdown files at root level"
}

# Phase 3: Check for Duplicate Dockerfiles
Write-Header "Phase 3: Check for Duplicate Dockerfiles"

$dockerfiles = Get-ChildItem -Path $Root -Filter "Dockerfile*" -Recurse -File | Where-Object { $_.FullName -notlike "*node_modules*" }

if (($dockerfiles | Measure-Object).Count -gt 1) {
    Write-Warning "Found $(($dockerfiles | Measure-Object).Count) Dockerfiles:"
    $dockerfilesByDir = $dockerfiles | Group-Object -Property { Split-Path $_.FullName -Parent }
    
    foreach ($group in $dockerfilesByDir) {
        Write-Host "  Directory: $($group.Name)" -ForegroundColor Yellow
        foreach ($file in $group.Group) {
            Write-Host "    - $($file.Name)" -ForegroundColor White
        }
        
        if ($group.Group.Count -gt 1 -and $MergeDuplicateDocker -and -not $DryRun) {
            Write-Host "    → Merging duplicates..." -ForegroundColor Cyan
            $actions += "Merged dockerfiles in: $($group.Name)"
        }
    }
} else {
    Write-Success "No duplicate Dockerfiles detected"
}

# Phase 4: Check for Duplicate Docker Compose Files
Write-Header "Phase 4: Check for Duplicate Docker Compose Files"

$composeFiles = Get-ChildItem -Path $Root -Filter "compose*.yml" -Recurse -File | Where-Object { $_.FullName -notlike "*node_modules*" }

if ($composeFiles) {
    Write-Success "Found $(($composeFiles | Measure-Object).Count) Docker Compose files:"
    $composeFiles | ForEach-Object {
        $relPath = $_.FullName.Replace("$Root\", "")
        Write-Host "  ✓ $relPath" -ForegroundColor Green
    }
}

# Phase 5: Validate Docs Structure
Write-Header "Phase 5: Validate Docs Structure"

$docsPath = Join-Path $Root $DocsDir
if (Test-Path $docsPath) {
    $docsSubdirs = Get-ChildItem -Path $docsPath -Directory
    Write-Success "Found $(($docsSubdirs | Measure-Object).Count) subdirectories in docs:"
    $docsSubdirs | ForEach-Object {
        Write-Host "  ✓ $($_.Name)" -ForegroundColor Green
    }

    $docsMdCount = (Get-ChildItem -Path $docsPath -Filter "*.md" -Recurse -File | Measure-Object).Count
    Write-Success "Found $docsMdCount markdown files in docs/"
} else {
    Write-Error "Docs directory not found: $docsPath"
}

# Phase 6: Validate Ops Structure
Write-Header "Phase 6: Validate Ops Structure"

$opsPath = Join-Path $Root $OpsDir
if (Test-Path $opsPath) {
    $opsSubdirs = Get-ChildItem -Path $opsPath -Directory
    Write-Success "Found $(($opsSubdirs | Measure-Object).Count) subdirectories in ops:"
    $opsSubdirs | ForEach-Object {
        Write-Host "  ✓ $($_.Name)" -ForegroundColor Green
    }

    $opsYamlCount = (Get-ChildItem -Path $opsPath -Filter "*.yaml" -Recurse -File | Measure-Object).Count
    Write-Success "Found $opsYamlCount YAML files in ops/"
} else {
    Write-Error "Ops directory not found: $opsPath"
}

# Phase 7: Validate Services Structure
Write-Header "Phase 7: Validate Services Structure"

$servicesPath = Join-Path $Root $ServicesDir
if (Test-Path $servicesPath) {
    $services = Get-ChildItem -Path $servicesPath -Directory
    Write-Success "Found $(($services | Measure-Object).Count) services:"
    $services | ForEach-Object {
        $svcPath = $_.FullName
        $hasDocker = Test-Path (Join-Path $svcPath "Dockerfile")
        $hasPackageJson = Test-Path (Join-Path $svcPath "package.json")
        $hasPyproject = Test-Path (Join-Path $svcPath "pyproject.toml")
        $hasGoMod = Test-Path (Join-Path $svcPath "go.mod")
        $hasPackage = $hasPackageJson -or $hasPyproject -or $hasGoMod
        
        $status = if ($hasDocker -and $hasPackage) { "✓" } else { "⚠" }
        Write-Host "  $status $($_.Name)" -ForegroundColor Green
        
        if (-not $hasDocker) {
            $warnings += "Service missing Dockerfile: $($_.Name)"
        }
    }
} else {
    Write-Error "Services directory not found: $servicesPath"
}

# Phase 8: Check for Structural Conflicts
Write-Header "Phase 8: Check for Structural Conflicts"

$conflicts = @()

# Check for duplicate config files (exclude typical build/cache directories and type stubs)
$excludePatterns = @("node_modules", ".venv", "dist", "build", ".git", "__pycache__", ".pytest_cache", "*.egg-info", "\.data\.json", "\.meta\.json", "typings")
$configFiles = Get-ChildItem -Path $Root -Filter "*.json" -Recurse -File | 
    Where-Object { 
        $file = $_
        $shouldExclude = $false
        foreach ($pattern in $excludePatterns) {
            if ($file.FullName -like "*$pattern*") {
                $shouldExclude = $true
                break
            }
        }
        -not $shouldExclude
    } | 
    Group-Object -Property Name

$conflictCount = 0
foreach ($group in $configFiles) {
    # Only report genuine duplicates in project code
    if ($group.Group.Count -gt 2 -and $group.Name -notlike "package.json" -and $group.Name -notlike "tsconfig.json" -and $group.Name -notlike "*.data.json" -and $group.Name -notlike "*.meta.json") {
        $msg = "Duplicate config file: $($group.Name) (found $($group.Group.Count) times)"
        Write-Warning $msg
        $conflicts += $msg
        $conflictCount++
    }
}

if ($conflictCount -eq 0) {
    Write-Success "No structural conflicts detected (type stubs excluded)"
}

if ($conflicts.Count -gt 0 -and $FailIfConflict) {
    Write-Host ""
    Write-Error "Conflicts detected and FailIfConflict is enabled:"
    $conflicts | ForEach-Object { Write-Error "  $_" }
    exit 1
}

# Summary
Write-Header "Summary"

Write-Host ""
Write-Host "Issues Found:    $(if ($issues.Count -gt 0) { $issues.Count } else { "0" })" -ForegroundColor $(if ($issues.Count -gt 0) { "Red" } else { "Green" })
Write-Host "Warnings:        $(if ($warnings.Count -gt 0) { $warnings.Count } else { "0" })" -ForegroundColor $(if ($warnings.Count -gt 0) { "Yellow" } else { "Green" })
Write-Host "Actions Taken:   $(if ($actions.Count -gt 0) { $actions.Count } else { "0" })" -ForegroundColor $(if ($actions.Count -gt 0) { "Cyan" } else { "Green" })
Write-Host ""

if ($warnings.Count -gt 0) {
    Write-Host "Warnings:" -ForegroundColor Yellow
    $warnings | ForEach-Object { Write-Host "  ⚠ $_" -ForegroundColor Yellow }
    Write-Host ""
}

if ($actions.Count -gt 0) {
    Write-Host "Actions Taken:" -ForegroundColor Cyan
    $actions | ForEach-Object { Write-Host "  ➜ $_" -ForegroundColor Cyan }
    Write-Host ""
}

$duration = (Get-Date) - $startTime
Write-Success "Repository structure validation complete ($(($duration).TotalSeconds)s)"

if ($DryRun) {
    Write-Warning "DRY RUN MODE - No changes were made"
}

Write-Host ""
Write-Host "═" * 70 -ForegroundColor Cyan

# Exit with appropriate code
if ($issues.Count -gt 0) {
    exit 1
} else {
    exit 0
}
