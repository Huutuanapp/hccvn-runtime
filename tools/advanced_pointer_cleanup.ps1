param(
  [switch]$DryRun = $true,
  [string]$LogPath = (Join-Path (Get-Location) ("audit/advanced_pointer_cleanup_{0}.csv" -f (Get-Date -Format 'yyyyMMdd_HHmmss')))
)

function IsImmutable([string]$path) {
  $fname = Split-Path -Leaf $path
  if ($path -like "*\.github\copilot-instructions.md") { return $true }
  if ($fname -like "*_FROZEN.md") { return $true }
  if ($fname -in @('GOVERNANCE_FROZEN.md','ARCHITECTURE_FROZEN.md','DOMAIN_MODEL_FROZEN.md','API_INTEGRATION_FROZEN.md','RUNBOOK_FROZEN.md')) { return $true }
  return $false
}

function IsAdvancedPointer([string]$path, [string]$content) {
  if (IsImmutable $path) { return $false }
  
  $lines = $content -split "`r?`n"
  $lineCount = $lines.Count
  
  # Pattern checks
  $hasSSOT = $content -match '(?i)Single\s*source\s*of\s*truth'
  $hasDeprecated = $content -match '(?i)This\s*document\s*is\s*deprecated'
  $hasPointerOnly = $content -match '(?i)POINTER\s*ONLY'
  $hasAuthRef = $content -match '(?i)AUTHORITATIVE_REFERENCE'
  
  # Check if any pattern matches
  if (-not ($hasSSOT -or $hasDeprecated -or $hasPointerOnly -or $hasAuthRef)) { return $false }
  
  # Short file check (< 200 lines)
  if ($lineCount -ge 200) { return $false }
  
  # Check if >70% is redirect text (count lines with meaningful redirect keywords)
  $redirectPatterns = @(
    '(?i)(single\s*source|deprecated|pointer|authoritative|refer\s*to|see\s*also|moved\s*to|redirected|obsolete|archived)',
    '(?i)(STATUS|ROLE|REFERENCE|POINTER)',
    '(?i)(docs/.*\.md)'
  )
  
  $redirectLines = 0
  foreach ($line in $lines) {
    $trimmed = $line.Trim()
    if ($trimmed.Length -eq 0 -or $trimmed -match '^#+\s*$' -or $trimmed -match '^[-=]+$') { continue }
    
    foreach ($pattern in $redirectPatterns) {
      if ($trimmed -match $pattern) {
        $redirectLines++
        break
      }
    }
  }
  
  $nonEmptyLines = ($lines | Where-Object { $_.Trim().Length -gt 0 }).Count
  if ($nonEmptyLines -eq 0) { return $false }
  
  $redirectRatio = $redirectLines / $nonEmptyLines
  if ($redirectRatio -gt 0.7) { return $true }
  
  return $false
}

$roots = @()
$docsRoot = Join-Path (Get-Location) 'docs'
if (Test-Path $docsRoot) { $roots += $docsRoot }
Get-ChildItem -Path (Join-Path (Get-Location) 'services') -Directory -Recurse -ErrorAction SilentlyContinue | ForEach-Object {
  $d = Join-Path $_.FullName 'docs'; if (Test-Path $d) { $roots += $d }
}
Get-ChildItem -Path (Join-Path (Get-Location) 'frontend-web') -Directory -Recurse -ErrorAction SilentlyContinue | ForEach-Object {
  $d = Join-Path $_.FullName 'docs'; if (Test-Path $d) { $roots += $d }
}

$actions = @()
foreach ($r in $roots) {
  Get-ChildItem -Path $r -Recurse -Filter *.md -File | ForEach-Object {
    $path = $_.FullName
    $content = Get-Content -Raw -Path $path
    
    if (IsAdvancedPointer $path $content) {
      $lines = ($content -split "`r?`n").Count
      $actions += [pscustomobject]@{
        Type = 'AdvancedPointerDelete'
        Path = $path
        Lines = $lines
        Reason = 'Matches advanced pointer criteria'
      }
      
      if (-not $DryRun) {
        Remove-Item -Path $path -Force
      }
    }
  }
}

if ($actions.Count -gt 0) {
  $dir = Split-Path -Parent $LogPath
  if (-not (Test-Path $dir)) { New-Item -ItemType Directory -Path $dir | Out-Null }
  $actions | Export-Csv -Path $LogPath -NoTypeInformation -Encoding UTF8
  Write-Host ("Advanced pointer cleanup: {0} files | DryRun={1} | Log: {2}" -f $actions.Count, $DryRun, $LogPath)
  $actions | Select-Object -First 10 | Format-Table -AutoSize
} else {
  Write-Host ("No advanced pointers found. DryRun={0}" -f $DryRun)
}
