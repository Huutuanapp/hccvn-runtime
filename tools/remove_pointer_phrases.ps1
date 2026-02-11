param(
  [string]$DocsDir = (Join-Path (Get-Location) 'docs'),
  [string]$LogPath = (Join-Path (Get-Location) ("audit/pointer_phrase_removals_{0}.csv" -f (Get-Date -Format 'yyyyMMdd_HHmmss')))
)

$changes = @()

Get-ChildItem -Path $DocsDir -Recurse -File | ForEach-Object {
  $orig = Get-Content -Raw -Path $_.FullName
  $updated = $orig -replace 'Single source of truth','Authoritative reference'
  $updated = $updated -replace 'POINTER','ARCHIVED'
  if ($updated -ne $orig) {
    Set-Content -Path $_.FullName -Value $updated -Encoding UTF8
    $relative = $_.FullName.Substring($DocsDir.Length).TrimStart('\\')
    $changes += [pscustomobject]@{
      Path = $relative
      Action = 'Replaced phrases'
    }
  }
}

if ($changes.Count -gt 0) {
  $dir = Split-Path -Parent $LogPath
  if (-not (Test-Path $dir)) { New-Item -ItemType Directory -Path $dir | Out-Null }
  $changes | Export-Csv -Path $LogPath -NoTypeInformation -Encoding UTF8
  Write-Host ('Updated {0} files. Log: {1}' -f $changes.Count, $LogPath)
} else {
  Write-Host 'No files required phrase updates.'
}
