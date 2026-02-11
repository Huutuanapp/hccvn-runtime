param(
  [string]$Root = ".",
  [string]$Output = "audit/structure_audit.json",
  [string]$Config = ""
)

$copilotPath = ".github/workflows/copilot-instructions.md"
if ($Config -and (Test-Path $Config)) {
  try {
    $cfg = Get-Content $Config -Raw | ConvertFrom-Json
    if ($cfg.CopilotInstructionsPath) {
      $copilotPath = $cfg.CopilotInstructionsPath
    }
  } catch {
    Write-Error "STRUCTURE AUDIT FAILED. Invalid config JSON at $Config"
    exit 1
  }
}

$required = @(
  "docs",
  "services",
  "core",
  "tools",
  ".github/workflows",
  $copilotPath
)

$missing = @()
foreach ($r in $required) {
  if (-not (Test-Path (Join-Path $Root $r))) {
    $missing += $r
  }
}

$result = [ordered]@{
  timestamp = (Get-Date).ToString("o")
  status    = if ($missing.Count -eq 0) { "PASS" } else { "FAIL" }
  missing   = $missing
}

$result | ConvertTo-Json -Depth 4 | Out-File $Output -Encoding UTF8

if ($missing.Count -gt 0) {
  Write-Error "STRUCTURE AUDIT FAILED. Missing: $($missing -join ', ')"
  exit 1
}

Write-Host "STRUCTURE AUDIT PASSED"
