param(
    [Parameter(Mandatory=$true)]
    [string]$DocsPath,

    [switch]$FrozenOnly,
    [switch]$NoAutoFix,

    [Parameter(Mandatory=$true)]
    [string]$Output
)

$errors = @()

if (-not (Test-Path $DocsPath)) {
    $errors += "DocsPath not found: $DocsPath"
}

$mdFiles = Get-ChildItem $DocsPath -Recurse -Filter "*.md"

foreach ($f in $mdFiles) {
    if ($FrozenOnly -and $f.Name -notmatch "_FROZEN\.md$") {
        continue
    }

    $content = Get-Content $f.FullName -Raw

    if ($content -match "POINTER ONLY|Single source of truth|This document is deprecated") {
        $errors += "Pointer phrase detected: $($f.FullName)"
    }
}

$result = @{
    phase   = "docs"
    passed  = ($errors.Count -eq 0)
    errors  = $errors
    checked = $mdFiles.Count
}

$result | ConvertTo-Json -Depth 5 | Set-Content $Output -Encoding UTF8

if ($errors.Count -gt 0) {
    Write-Error "DOCS VERIFY FAILED"
    exit 1
}

Write-Host "DOCS VERIFY PASSED"
