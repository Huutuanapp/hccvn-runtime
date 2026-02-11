param(
    [Parameter(Mandatory=$true)]
    [string]$ServicesPath,

    [Parameter(Mandatory=$true)]
    [string]$Ruleset,

    [Parameter(Mandatory=$true)]
    [string]$Output,

    # Optional flag to align with governance runner; currently no auto-fix logic implemented
    [Parameter(Mandatory=$false)]
    [switch]$Fix
)

$errors = @()

if (-not (Test-Path $ServicesPath)) {
    $errors += "ServicesPath not found: $ServicesPath"
}

if (-not (Test-Path $Ruleset)) {
    $errors += "Ruleset not found: $Ruleset"
}

# Parse ruleset to extract allowed patterns and exceptions
$allowedPatterns = @()
$exceptions = @()

if (Test-Path $Ruleset) {
    $rulesetContent = Get-Content $Ruleset -Raw
    
    # Extract allowed patterns (simple YAML parsing)
    if ($rulesetContent -match "allowed_patterns:\s*\n([\s\S]*?)(?:\n\s{0,2}\w|$)") {
        $allowedSection = $matches[1]
        $allowedPatterns = $allowedSection | Select-String '- "([^"]+)"' -AllMatches | ForEach-Object { $_.Matches.Groups[1].Value }
    }
    
    # Extract exceptions
    if ($rulesetContent -match "exceptions:\s*\n([\s\S]*?)(?:\n\s{0,2}\w|$)") {
        $exceptionsSection = $matches[1]
        $exceptions = $exceptionsSection | Select-String '- "([^"]+)"' -AllMatches | ForEach-Object { $_.Matches.Groups[1].Value }
    }
}

$pyFiles = Get-ChildItem $ServicesPath -Recurse -Include *.py

foreach ($f in $pyFiles) {
    $content = Get-Content $f.FullName -Raw
    # Get relative path by removing the services path prefix
    $fullPath = $f.FullName
    $servicePrefixLen = "$ServicesPath\".Length
    $relativePath = $fullPath.Substring($servicePrefixLen) -replace "\\", "/"

    # Check if file matches any exception patterns
    $isExcepted = $false
    foreach ($ex in $exceptions) {
        # Simple glob pattern matching
        # **/scripts/** matches any path containing /scripts/
        # **/*_test.py matches any path ending in _test.py
        # **/alembic/** matches any path containing /alembic/
        
        if ($ex -eq "**/scripts/**" -and $relativePath -match "scripts/") {
            $isExcepted = $true
            break
        }
        if ($ex -eq "**/tests/**" -and $relativePath -match "tests/") {
            $isExcepted = $true
            break
        }
        if ($ex -eq "**/alembic/**" -and $relativePath -match "alembic/") {
            $isExcepted = $true
            break
        }
        if ($ex -eq "**/*_test.py" -and $relativePath -match "_test\.py$") {
            $isExcepted = $true
            break
        }
        if ($ex -eq "**/conftest.py" -and $relativePath -match "conftest\.py$") {
            $isExcepted = $true
            break
        }
        if ($ex -eq "**/verify_*.py" -and $relativePath -match "verify_.+\.py$") {
            $isExcepted = $true
            break
        }
    }

    # Check for imports against allowed patterns
    if ($content -match "from tfy\.||import tfy\.") {
        $isAllowed = $false
        foreach ($pattern in $allowedPatterns) {
            if ("tfy.*" -match $pattern -or $pattern -eq "tfy.*") {
                $isAllowed = $true
                break
            }
        }
        if (-not $isAllowed) {
            $errors += "Invalid import (tfy.*): $($f.FullName)"
        }
    }

    # Check for debug prints (skip if excepted)
    if ($content -match "print\(" -and -not $isExcepted) {
        $errors += "Debug print found: $($f.FullName)"
    }
}

$result = @{
    phase   = "code"
    passed  = ($errors.Count -eq 0)
    errors  = $errors
    checked = $pyFiles.Count
}

$result | ConvertTo-Json -Depth 5 | Set-Content $Output -Encoding UTF8

if ($errors.Count -gt 0) {
    Write-Error "CODE CONSISTENCY FAILED"
    exit 1
}

Write-Host "CODE CONSISTENCY PASSED"
