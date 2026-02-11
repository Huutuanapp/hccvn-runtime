param(
  [string]$OutCsv = (Join-Path (Get-Location) 'audit/md_hash_targets.csv')
)

function IsImmutable([string]$path) {
  $fname = Split-Path -Leaf $path
  if ($path -like "*\/.github\/copilot-instructions.md") { return $true }
  if ($fname -like "*_FROZEN.md") { return $true }
  if ($fname -in @('GOVERNANCE_FROZEN.md','ARCHITECTURE_FROZEN.md','DOMAIN_MODEL_FROZEN.md','API_INTEGRATION_FROZEN.md','RUNBOOK_FROZEN.md')) { return $true }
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

$rows = @()
foreach ($r in $roots) {
  Get-ChildItem -Path $r -Recurse -Filter *.md -File | ForEach-Object {
    if (IsImmutable $_.FullName) { return }
    $h = Get-FileHash -Algorithm SHA256 -Path $_.FullName
    $rows += [pscustomobject]@{ Root=$r; RelativePath = $_.FullName.Substring($r.Length).TrimStart('\\'); Hash = $h.Hash }
  }
}

$dir = Split-Path -Parent $OutCsv
if (-not (Test-Path $dir)) { New-Item -ItemType Directory -Path $dir | Out-Null }
$rows | Export-Csv -Path $OutCsv -NoTypeInformation -Encoding UTF8
Write-Host ('Target hash report: {0} ({1} files)' -f $OutCsv, $rows.Count)
