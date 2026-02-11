param(
  [string]$DocsDir = (Join-Path (Get-Location) 'docs'),
  [string]$OutCsv = (Join-Path (Get-Location) 'audit/md_hash.csv')
)

$rows = Get-ChildItem -Path $DocsDir -Recurse -Filter *.md |
  Where-Object { $_.FullName -notmatch 'FROZEN' } |
  ForEach-Object {
    $h = Get-FileHash -Algorithm SHA256 -Path $_.FullName
    [pscustomobject]@{
      RelativePath = $_.FullName.Substring($DocsDir.Length).TrimStart('\\')
      Hash = $h.Hash
    }
  }

$dir = Split-Path -Parent $OutCsv
if (-not (Test-Path $dir)) { New-Item -ItemType Directory -Path $dir | Out-Null }
$rows | Export-Csv -Path $OutCsv -NoTypeInformation -Encoding UTF8
Write-Host ('Hash report written: {0} ({1} files)' -f $OutCsv, $rows.Count)
