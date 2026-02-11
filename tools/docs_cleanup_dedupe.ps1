param(
  [switch]$DryRun = $true,
  [string]$LogPath = (Join-Path (Get-Location) ("audit/cleanup_{0}.csv" -f (Get-Date -Format 'yyyyMMdd_HHmmss')))
)

function IsImmutable([string]$path) {
  $fname = Split-Path -Leaf $path
  if ($path -like "*\/.github\/copilot-instructions.md") { return $true }
  if ($fname -like "*_FROZEN.md") { return $true }
  if ($fname -in @('GOVERNANCE_FROZEN.md','ARCHITECTURE_FROZEN.md','DOMAIN_MODEL_FROZEN.md','API_INTEGRATION_FROZEN.md','RUNBOOK_FROZEN.md')) { return $true }
  return $false
}

function IsPointerDoc([string]$content) {
  $lines = $content -split "`r?`n"
  if ($content -match '(?i)Single\s*source\s*of\s*truth|POINTER|Ngu?n\s*chính.*duy\s*nh?t') { return $true }
  if ($content -match '(?i)^#\s*Archived\s*Document' -and $lines.Length -le 12) { return $true }
  if ($content -match '(?i)Authoritative\s*reference' -and $lines.Length -le 12) { return $true }
  return $false
}

function SelectCanonical([string[]]$paths) {
  $preferredOrder = @('docs\', 'services\', 'frontend-web\')
  $candidates = @()
  foreach ($prefix in $preferredOrder) {
    $candidates = $paths | Where-Object { $_ -like ("*" + $prefix + "*") }
    if ($candidates.Count -gt 0) { break }
  }
  if ($candidates.Count -eq 0) { $candidates = $paths }
  $sorted = $candidates | Sort-Object { $_.Length }
  return $sorted | Select-Object -First 1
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

$targets = @()
foreach ($r in $roots) {
  $targets += Get-ChildItem -Path $r -Recurse -Filter *.md -File
}

$pointerActions = @()
$nonPointerEntries = @()

foreach ($f in $targets) {
  $path = $f.FullName
  if (IsImmutable $path) { continue }
  $content = Get-Content -Raw -Path $path
  if (IsPointerDoc $content) {
    $pointerActions += [pscustomobject]@{ Type='PointerDelete'; Path=$path }
    if (-not $DryRun) { Remove-Item -Path $path -Force }
  } else {
    $h = Get-FileHash -Algorithm SHA256 -Path $path
    $nonPointerEntries += [pscustomobject]@{ Path=$path; Hash=$h.Hash }
  }
}

$dupActions = @()
$groups = $nonPointerEntries | Group-Object Hash | Where-Object { $_.Count -gt 1 }
foreach ($g in $groups) {
  $paths = $g.Group | ForEach-Object { $_.Path }
  $canonical = SelectCanonical $paths
  foreach ($p in $paths) {
    if ($p -eq $canonical) { continue }
    if (IsImmutable $p) { continue }
    $dupActions += [pscustomobject]@{ Type='DuplicateMerge'; Path=$p; Canonical=$canonical; Hash=$g.Name }
    if (-not $DryRun) { Remove-Item -Path $p -Force }
  }
}

$actions = $pointerActions + $dupActions
if ($actions.Count -gt 0) {
  $dir = Split-Path -Parent $LogPath
  if (-not (Test-Path $dir)) { New-Item -ItemType Directory -Path $dir | Out-Null }
  $actions | Export-Csv -Path $LogPath -NoTypeInformation -Encoding UTF8
  Write-Host ("Planned actions: {0} | DryRun={1} | Log: {2}" -f $actions.Count, $DryRun, $LogPath)
} else {
  Write-Host ("No actions required. DryRun={0}" -f $DryRun)
}
