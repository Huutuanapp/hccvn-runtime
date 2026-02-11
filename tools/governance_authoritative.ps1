param(
    # Core authoritative parameters
    [Parameter(Mandatory=$false)]
    [ValidateSet("authoritative")]
    [string]$Mode = "authoritative",

    [Parameter(Mandatory=$false)]
    [ValidateSet("development", "staging", "production")]
    [string]$Profile = "production",

    [Parameter(Mandatory=$false)]
    [string[]]$Target = @("all"),

    # Behavior flags
    [Parameter(Mandatory=$false)]
    [switch]$NonInteractive,

    [Parameter(Mandatory=$false)]
    [switch]$NoPrompt,

    [Parameter(Mandatory=$false)]
    [switch]$AutoFix,

    [Parameter(Mandatory=$false)]
    [switch]$FailHard,

    [Parameter(Mandatory=$false)]
    [int]$RetryOnFailure = 5,

    # File governance
    [Parameter(Mandatory=$false)]
    [switch]$BlockNewFiles,

    [Parameter(Mandatory=$false)]
    [switch]$BlockRootFiles,

    [Parameter(Mandatory=$false)]
    [switch]$EnforceCanonicalStructure,

    [Parameter(Mandatory=$false)]
    [switch]$RemoveDuplicates,

    [Parameter(Mandatory=$false)]
    [switch]$CleanupArtifacts,

    # Validation flags
    [Parameter(Mandatory=$false)]
    [switch]$ValidateDocker,

    [Parameter(Mandatory=$false)]
    [switch]$ValidateCompose,

    [Parameter(Mandatory=$false)]
    [switch]$ValidateHelm,

    [Parameter(Mandatory=$false)]
    [switch]$ValidateOpenAPI,

    # Runtime flags
    [Parameter(Mandatory=$false)]
    [switch]$RunDocker,

    [Parameter(Mandatory=$false)]
    [switch]$RunBackend,

    [Parameter(Mandatory=$false)]
    [switch]$RunFrontend,

    # Verification flags
    [Parameter(Mandatory=$false)]
    [switch]$VerifyApiContract,

    [Parameter(Mandatory=$false)]
    [switch]$VerifyHealth,

    # Report generation
    [Parameter(Mandatory=$false)]
    [switch]$GenerateCanonicalMap,

    [Parameter(Mandatory=$false)]
    [switch]$GenerateDiffReport,

    [Parameter(Mandatory=$false)]
    [switch]$Bilingual,

    [Parameter(Mandatory=$false)]
    [string]$OutputDir = "docs/_audit/runtime"
)

<#
GOVERNANCE AUTHORITATIVE MODE
Purpose-built wrapper for authoritative governance enforcement.
Maps high-level flags to governance_run.ps1 parameters.
#>

$ErrorActionPreference = "Stop"

# Map authoritative flags to governance_run.ps1 parameters
$governanceParams = @{
    Mode = $Mode
    Profile = $Profile
    Target = $Target
    NonInteractive = $true
    AutoFix = $AutoFix
    Enforce = $FailHard
    RetryOnFailure = $RetryOnFailure
    FixOnFailure = $true
    OutputDir = $OutputDir
}

# File governance
if ($BlockNewFiles) {
    $governanceParams.BlockNewFiles = $true
}

if ($BlockRootFiles) {
    $governanceParams.BlockRootMd = $true
}

if ($EnforceCanonicalStructure) {
    $governanceParams.ValidateStructure = $true
    $governanceParams.EnforceStructure = $true
}

if ($RemoveDuplicates) {
    $governanceParams.RemoveDuplicates = $true
}

if ($CleanupArtifacts) {
    $governanceParams.CleanupTestArtifacts = $true
}

# Validation
if ($ValidateDocker) {
    $governanceParams.ValidateDocker = $true
}

if ($ValidateCompose) {
    $governanceParams.ValidateCompose = $true
}

if ($ValidateHelm) {
    $governanceParams.ValidateHelm = $true
}

if ($ValidateOpenAPI) {
    $governanceParams.ValidateOpenAPI = $true
}

# Runtime
if ($RunDocker) {
    $governanceParams.RunDocker = $true
}

if ($RunBackend) {
    $governanceParams.RunBackend = $true
}

if ($RunFrontend) {
    $governanceParams.RunFrontend = $true
}

# Verification
if ($VerifyApiContract) {
    $governanceParams.VerifyApiContract = $true
}

if ($VerifyHealth) {
    $governanceParams.VerifyHealth = $true
}

# Reports
if ($GenerateCanonicalMap) {
    $governanceParams.GenerateCanonicalMap = $true
}

if ($Bilingual) {
    $governanceParams.Bilingual = $true
}

# Build the invocation
Write-Host "════════════════════════════════════════════════════════════"
Write-Host "GOVERNANCE AUTHORITATIVE MODE" -ForegroundColor Cyan
Write-Host "════════════════════════════════════════════════════════════"
Write-Host ""
Write-Host "Parameters:"
$governanceParams.GetEnumerator() | Sort-Object Name | ForEach-Object {
    Write-Host "  $($_.Key): $($_.Value)"
}
Write-Host ""

# Execute governance_run.ps1
$governanceScript = Join-Path $PSScriptRoot "governance_run.ps1"
if (-not (Test-Path $governanceScript)) {
    Write-Error "governance_run.ps1 not found at $governanceScript"
    exit 1
}

try {
    $splatParams = @{}
    foreach ($key in $governanceParams.Keys) {
        $splatParams[$key] = $governanceParams[$key]
    }

    & pwsh -NoLogo -ExecutionPolicy Bypass -File $governanceScript @splatParams

    if ($LASTEXITCODE -eq 0) {
        Write-Host ""
        Write-Host "════════════════════════════════════════════════════════════"
        Write-Host "✅ GOVERNANCE AUTHORITATIVE RUN PASSED" -ForegroundColor Green
        Write-Host "════════════════════════════════════════════════════════════"

        # Generate diff report if requested
        if ($GenerateDiffReport) {
            Write-Host ""
            Write-Host "Generating diff report..."
            $reportPath = Join-Path $OutputDir "diff_report.md"
            
            if (-not (Test-Path $OutputDir)) {
                New-Item -ItemType Directory -Path $OutputDir | Out-Null
            }

            $diffReport = @()
            $diffReport += "# Governance Diff Report"
            $diffReport += ""
            $diffReport += "- Generated: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss K')"
            $diffReport += "- Profile: $Profile"
            $diffReport += "- Mode: authoritative"
            $diffReport += ""
            $diffReport += "## Summary"
            $diffReport += "- BlockNewFiles: $BlockNewFiles"
            $diffReport += "- BlockRootFiles: $BlockRootFiles"
            $diffReport += "- EnforceCanonicalStructure: $EnforceCanonicalStructure"
            $diffReport += "- RemoveDuplicates: $RemoveDuplicates"
            $diffReport += "- CleanupArtifacts: $CleanupArtifacts"
            $diffReport += "- ValidateDocker: $ValidateDocker"
            $diffReport += "- ValidateCompose: $ValidateCompose"
            $diffReport += "- ValidateHelm: $ValidateHelm"
            $diffReport += "- ValidateOpenAPI: $ValidateOpenAPI"
            $diffReport += ""
            $diffReport += "## Governance Checks"
            $diffReport += "All governance checks passed in authoritative mode."
            $diffReport += ""

            if ($Bilingual) {
                $diffReport += "## Báo cáo (Tiếng Việt)"
                $diffReport += "Tất cả các kiểm tra governance đã vượt qua ở chế độ authoritative."
                $diffReport += ""
            }

            $diffReport -join "`n" | Set-Content -Path $reportPath -Encoding UTF8
            Write-Host "✅ Diff report generated at $reportPath"
        }

        exit 0
    } else {
        Write-Host ""
        Write-Host "════════════════════════════════════════════════════════════"
        Write-Host "❌ GOVERNANCE AUTHORITATIVE RUN FAILED" -ForegroundColor Red
        Write-Host "════════════════════════════════════════════════════════════"
        exit 1
    }
}
catch {
    Write-Error "Governance execution failed: $_"
    exit 1
}
