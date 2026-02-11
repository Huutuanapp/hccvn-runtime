Param()
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$docsPath = "D:\HCCVN-AI\docs"
$inventoryCsv = Join-Path $docsPath '_analysis_md_inventory.csv'
$authMapJson = Join-Path $docsPath '_analysis_authoritative_map.json'

$frozen = @(
  'ARCHITECTURE_FROZEN.md',
  'DOMAIN_MODEL_FROZEN.md',
  'GOVERNANCE_FROZEN.md',
  'RUNBOOK_FROZEN.md',
  'AI_RUNTIME_FROZEN.md',
  'API_INTEGRATION_FROZEN.md'
)

$inventory = Import-Csv -Path $inventoryCsv

$groups = @{}
foreach ($item in $inventory) {
    if ($frozen -contains [System.IO.Path]::GetFileName($item.FilePath)) {
        continue
    }
    
    $fp = $item.Fingerprint
    if (-not $groups[$fp]) {
        $groups[$fp] = New-Object System.Collections.Generic.List[object]
    }
    $groups[$fp].Add($item)
}

$authMap = New-Object System.Collections.Generic.List[object]

foreach ($fp in $groups.Keys) {
    $group = $groups[$fp]
    if ($group.Count -eq 1) {
        $authMap.Add([PSCustomObject]@{
            Function = [System.IO.Path]::GetFileNameWithoutExtension($group[0].FilePath)
            Fingerprint = $fp
            FileGOC = $group[0].FilePath
            FilePHU = @()
            Reason = "Unique"
        })
        continue
    }
    
    $candidates = $group | ForEach-Object {
        $rel = $_.FilePath
        $domain = ($rel -split '\\')[0]
        $inArchive = $rel -match '99_ARCHIVE'
        $inGenerated = $rel -match '_generated|openapi'
        
        $domainScore = @{
            '01_ARCHITECTURE' = 100
            '02_DOMAIN' = 95
            '03_SECURITY_IDENTITY' = 90
            '04_GOVERNANCE' = 85
            '05_AGI_AGENT' = 80
            '05_RUNBOOK' = 80
            '06_API' = 75
            '07_RUNBOOK' = 70
            '08_USER_GUIDE' = 50
            '00_INDEX' = 40
        }[$domain]
        
        if ($null -eq $domainScore) { $domainScore = 10 }
        if ($inArchive) { $domainScore -= 50 }
        if ($inGenerated) { $domainScore -= 40 }
        
        [PSCustomObject]@{
            Item = $_
            Score = $domainScore
            Size = [int]$_.Size
        }
    }
    
    $authoritative = $candidates | 
        Sort-Object @{Expression='Score';Descending=$true}, @{Expression='Size';Descending=$true} |
        Select-Object -First 1
    
    $duplicates = $candidates | 
        Where-Object { $_.Item.FilePath -ne $authoritative.Item.FilePath } |
        ForEach-Object { $_.Item.FilePath }
    
    $authMap.Add([PSCustomObject]@{
        Function = [System.IO.Path]::GetFileNameWithoutExtension($authoritative.Item.FilePath)
        Fingerprint = $fp
        FileGOC = $authoritative.Item.FilePath
        FilePHU = @($duplicates)
        Reason = "Selected from $($group.Count) duplicates by score/size"
    })
}

$authMap | ConvertTo-Json -Depth 5 | Out-File -Path $authMapJson -Encoding UTF8
Write-Output "Authoritative map saved: $authMapJson ($($authMap.Count) functions)"
