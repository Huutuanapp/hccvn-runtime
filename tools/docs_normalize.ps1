param(
  [string]$DocsDir = (Join-Path (Get-Location) 'docs'),
  [string]$LogPath = (Join-Path (Get-Location) ("audit/pointer_normalize_{0}.csv" -f (Get-Date -Format 'yyyyMMdd_HHmmss')))
)

$normalized = @()

Get-ChildItem -Path $DocsDir -Recurse -Filter *.md |
  Where-Object { $_.FullName -notmatch 'FROZEN' } |
  ForEach-Object {
    $content = Get-Content -Raw -Path $_.FullName
    if ($content -match 'Single source of truth|POINTER') {
      $relative = $_.FullName.Substring($DocsDir.Length).TrimStart('\\')
      $new = @(
        '# Archived Document',
        '',
        'This document is archived. Refer to docs/AI_RUNTIME_FROZEN.md for the authoritative reference.',
        '',
        ('Source path: {0}' -f $relative)
      )
      Set-Content -Path $_.FullName -Value $new -Encoding UTF8
      $normalized += [pscustomobject]@{
        Path = $relative
        Action = 'Normalized'
      }
    }
  }

if ($normalized.Count -gt 0) {
  $dir = Split-Path -Parent $LogPath
  if (-not (Test-Path $dir)) { New-Item -ItemType Directory -Path $dir | Out-Null }
  $normalized | Export-Csv -Path $LogPath -NoTypeInformation -Encoding UTF8
  Write-Host ('Normalized {0} files. Log: {1}' -f $normalized.Count, $LogPath)
} else {
  Write-Host 'No pointer files found or updated.'
}
