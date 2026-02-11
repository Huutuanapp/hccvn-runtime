Param()
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$docsPath = "D:\HCCVN-AI\docs"
$outputCsv = Join-Path $docsPath '_analysis_md_inventory.csv'

$results = New-Object System.Collections.Generic.List[object]

$files = Get-ChildItem -Path $docsPath -Recurse -Filter '*.md'
foreach ($file in $files) {
    try {
        $content = Get-Content -Path $file.FullName -Raw -ErrorAction SilentlyContinue
        if (-not $content) { continue }
        
        $lines = $content -split "`n"
        $firstLines = ($lines | Select-Object -First 10) -join " "
        $titleMatch = $lines | Where-Object { $_ -match '^#+\s+(.+)$' } | Select-Object -First 1
        $title = if ($titleMatch -match '^#+\s+(.+)$') { $matches[1] } else { "NO_TITLE" }
        
        $relPath = [System.IO.Path]::GetRelativePath($docsPath, $file.FullName)
        $fingerprint = ($title + $firstLines).ToLower() -replace '\s+', ' '
        
        $results.Add([PSCustomObject]@{
            FilePath = $relPath
            FullPath = $file.FullName
            Title = $title
            Size = $file.Length
            Fingerprint = $fingerprint.Substring(0, [Math]::Min(500, $fingerprint.Length))
            FirstLines = $firstLines.Substring(0, [Math]::Min(300, $firstLines.Length))
        })
    }
    catch {
        Write-Warning "Error processing $($file.FullName): $_"
    }
}

$results | Export-Csv -Path $outputCsv -NoTypeInformation -Encoding UTF8
Write-Output "Inventory saved: $outputCsv ($($results.Count) files)"
