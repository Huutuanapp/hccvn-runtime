# FINAL COMPREHENSIVE STRUCTURE AUDIT
# Identifies all duplicates, misplacements, and unnecessary files
# Purpose: Lock final structure to prevent future chaos

param(
    [switch]$ExecuteFix = $false
)

$projectRoot = "D:\HCCVN-AI"
$timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
$reportPath = Join-Path $projectRoot "audit\final_structure_audit_$timestamp.json"

Write-Host "`n" + ("="*70) -ForegroundColor Cyan
Write-Host "🔍 FINAL COMPREHENSIVE PROJECT STRUCTURE AUDIT" -ForegroundColor Green
Write-Host "="*70 -ForegroundColor Cyan
Write-Host "Timestamp: $timestamp" -ForegroundColor Gray
Write-Host ""

$audit = @{
    timestamp = $timestamp
    duplicates = @()
    misplaced_files = @()
    unnecessary_items = @()
    recommendations = @()
    actions_taken = @()
}

# SECTION 1: Find genuine project file duplicates (not in dependencies)
Write-Host "📋 SECTION 1: IDENTIFYING DUPLICATE FILES IN PROJECT" -ForegroundColor Yellow
Write-Host "-" * 70

$excludePaths = @('\.venv\', '\.mypy_cache\', '\node_modules\', '\.pytest_cache\', '\domains\')

$allProjectFiles = Get-ChildItem -Path $projectRoot -Recurse -File -ErrorAction SilentlyContinue |
    Where-Object {
        $path = $_.FullName
        $excluded = $false
        foreach ($exclude in $excludePaths) {
            if ($path -match [regex]::Escape($exclude)) {
                $excluded = $true
                break
            }
        }
        -not $excluded
    }

$fileGroups = $allProjectFiles | Group-Object -Property Name | Where-Object { $_.Count -gt 1 }

$duplicateCount = 0
foreach ($group in $fileGroups) {
    # Skip common legitimate duplicates (.env.example, main.py in services, etc)
    $isLegitimate = @('.env.example', '.gitkeep') -contains $group.Name
    
    if (-not $isLegitimate) {
        $duplicate = @{
            filename = $group.Name
            count = $group.Count
            locations = @($group.Group | ForEach-Object { $_.FullName -replace [regex]::Escape($projectRoot), "" })
            issue = ""
        }
        
        # Categorize the issue
        if ($duplicate.filename -match "\.py$") {
            $duplicate.issue = "PYTHON FILE DUPLICATION"
        } elseif ($duplicate.filename -match "\.yaml|\.yml$") {
            $duplicate.issue = "YAML CONFIGURATION DUPLICATION"
        } elseif ($duplicate.filename -match "\.md$") {
            $duplicate.issue = "DOCUMENTATION DUPLICATION"
        } else {
            $duplicate.issue = "CONFIGURATION DUPLICATION"
        }
        
        $audit.duplicates += $duplicate
        Write-Host "⚠️  $($duplicate.filename)" -ForegroundColor Red
        Write-Host "   Issue: $($duplicate.issue) ($($duplicate.count) copies)" -ForegroundColor Gray
        $duplicate.locations | ForEach-Object { Write-Host "      • $_" }
        $duplicateCount++
    }
}

Write-Host "`n✓ Found $duplicateCount genuine duplicates`n"

# SECTION 2: Check for misplaced files
Write-Host "📋 SECTION 2: IDENTIFYING MISPLACED FILES" -ForegroundColor Yellow
Write-Host "-" * 70

$expectedStructure = @{
    "\.md$" = @("/docs", "/root")  # Markdown files should be in docs or root
    "\.py$" = @("/services/", "/tools/", "/core/")  # Python files in services, tools, core
    "\.sh$" = @("/tools/")  # Shell scripts in tools
    "\.ps1$" = @("/tools/", "/ops/")  # PowerShell scripts in tools or ops
    "\.json$" = @("/docs/api/", "/ops/")  # JSON files in docs/api or ops
    "\.yaml$|\.yml$" = @("/ops/", "/core/")  # YAML in ops or core
}

$misplacedCount = 0
foreach ($file in $allProjectFiles) {
    $filename = $file.Name
    $relativePath = $file.FullName -replace [regex]::Escape($projectRoot), ""
    
    # Check if file type should be in specific location
    foreach ($pattern in $expectedStructure.Keys) {
        if ($filename -match $pattern) {
            $isInCorrectLocation = $false
            foreach ($location in $expectedStructure[$pattern]) {
                if ($relativePath -match [regex]::Escape($location)) {
                    $isInCorrectLocation = $true
                    break
                }
            }
            
            # Flag specific misplacements
            if (-not $isInCorrectLocation -and $relativePath -notmatch "\\build\\|\\audit") {
                if ($filename -ne "README.md" -and $filename -ne "GOVERNANCE_FROZEN.md" -and `
                    $filename -ne "QUICK_REFERENCE.md" -and $filename -ne "package.json" -and `
                    $filename -ne "requirements.txt" -and $filename -ne "openapitools.json") {
                    
                    $misplaced = @{
                        filename = $filename
                        location = $relativePath
                        expected_location = $expectedStructure[$pattern] -join " or "
                    }
                    
                    $audit.misplaced_files += $misplaced
                    Write-Host "⚠️  $filename" -ForegroundColor Yellow
                    Write-Host "   Current: $relativePath" -ForegroundColor Gray
                    Write-Host "   Expected: $($misplaced.expected_location)" -ForegroundColor Gray
                    $misplacedCount++
                }
            }
        }
    }
}

Write-Host "`n✓ Found $misplacedCount misplaced files`n"

# SECTION 3: Identify unnecessary directories/files
Write-Host "📋 SECTION 3: IDENTIFYING UNNECESSARY ITEMS" -ForegroundColor Yellow
Write-Host "-" * 70

$unnecessaryPatterns = @(
    @{ path = "\.git/"; reason = "Version control metadata (should use .gitignore)" },
    @{ path = "\.DS_Store"; reason = "macOS metadata" },
    @{ path = "Thumbs\.db"; reason = "Windows thumbnail cache" },
    @{ path = "\.vscode/settings.json"; reason = "User-specific VS Code settings" },
    @{ path = "old_|backup_|unused_|temp_|test_"; reason = "Deprecated/test files" }
)

$unnecessaryCount = 0
foreach ($pattern in $unnecessaryPatterns) {
    $found = Get-ChildItem -Path $projectRoot -Recurse -ErrorAction SilentlyContinue | 
        Where-Object { $_.Name -match $pattern.path } |
        Select-Object -First 5
    
    if ($found) {
        foreach ($item in $found) {
            $audit.unnecessary_items += @{
                path = $item.FullName -replace [regex]::Escape($projectRoot), ""
                reason = $pattern.reason
            }
            Write-Host "⚠️  $(Split-Path -Leaf $item.FullName)" -ForegroundColor Magenta
            Write-Host "   Path: $(Split-Path -Parent $item.FullName | Split-Path -Leaf)" -ForegroundColor Gray
            Write-Host "   Reason: $($pattern.reason)" -ForegroundColor Gray
            $unnecessaryCount++
        }
    }
}

Write-Host "`n✓ Found $unnecessaryCount unnecessary items`n"

# SECTION 4: Generate recommendations
Write-Host "📋 SECTION 4: RECOMMENDATIONS" -ForegroundColor Yellow
Write-Host "-" * 70

# Duplicate recommendations
if ($audit.duplicates.Count -gt 0) {
    Write-Host "`n🔧 DUPLICATE FILES:" -ForegroundColor Green
    foreach ($dup in $audit.duplicates) {
        if ($dup.filename -match "\.py$") {
            $audit.recommendations += "DELETE: $($dup.filename) in alternate location (keep in /services/ or /api/)"
            Write-Host "   • DELETE: $($dup.filename) (keep in primary location only)" -ForegroundColor Yellow
        }
    }
}

# Misplaced files recommendations
if ($audit.misplaced_files.Count -gt 0) {
    Write-Host "`n📁 MISPLACED FILES:" -ForegroundColor Green
    foreach ($misplaced in $audit.misplaced_files | Select-Object -First 5) {
        $recommendation = "MOVE: $($misplaced.filename) from $($misplaced.location) → $($misplaced.expected_location)"
        $audit.recommendations += $recommendation
        Write-Host "   • MOVE: $($misplaced.filename)" -ForegroundColor Yellow
    }
}

# SECTION 5: Final Structure Report
Write-Host "`n📊 FINAL STRUCTURE REPORT" -ForegroundColor Cyan
Write-Host "-" * 70

$stats = @{
    total_duplicates = $audit.duplicates.Count
    total_misplaced = $audit.misplaced_files.Count
    total_unnecessary = $audit.unnecessary_items.Count
    critical_issues = ($audit.duplicates.Count * 2) + ($audit.misplaced_files.Count) + ($audit.unnecessary_items.Count)
}

Write-Host "`n📈 Summary:" -ForegroundColor Green
Write-Host "  Duplicate Files: $($stats.total_duplicates)" -ForegroundColor $(if($stats.total_duplicates -gt 0) { "Red" } else { "Green" })
Write-Host "  Misplaced Files: $($stats.total_misplaced)" -ForegroundColor $(if($stats.total_misplaced -gt 0) { "Yellow" } else { "Green" })
Write-Host "  Unnecessary Items: $($stats.total_unnecessary)" -ForegroundColor $(if($stats.total_unnecessary -gt 0) { "Magenta" } else { "Green" })
Write-Host "  ────────────────────────"
Write-Host "  CRITICAL ISSUES: $($stats.critical_issues)" -ForegroundColor $(if($stats.critical_issues -gt 0) { "Red" } else { "Green" })

# Save audit report
if (-not (Test-Path (Split-Path $reportPath))) {
    New-Item -Path (Split-Path $reportPath) -ItemType Directory -Force | Out-Null
}

$audit | ConvertTo-Json -Depth 5 | Out-File $reportPath
Write-Host "`n✅ Audit report saved to: audit/final_structure_audit_$timestamp.json`n"

if ($ExecuteFix) {
    Write-Host "⚙️  EXECUTING FIXES..." -ForegroundColor Cyan
    
    # Delete duplicate .py files (keep in api/, remove from services/)
    foreach ($dup in $audit.duplicates | Where-Object { $_.filename -match "\.py$" }) {
        foreach ($loc in $dup.locations) {
            if ($loc -match "\\services\\") {
                $fullPath = Join-Path $projectRoot $loc
                if (Test-Path $fullPath) {
                    Remove-Item $fullPath -Force
                    Write-Host "   ✓ Deleted: $loc" -ForegroundColor Green
                    $audit.actions_taken += "DELETE: $loc"
                }
            }
        }
    }
}

Write-Host "`n" + ("="*70) -ForegroundColor Cyan
Write-Host "✅ AUDIT COMPLETE" -ForegroundColor Green
Write-Host "="*70 -ForegroundColor Cyan + "`n"

# Return statistics
return $stats
