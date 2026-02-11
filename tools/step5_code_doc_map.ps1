Param()
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$root = "D:\HCCVN-AI"
$codeDirs = @("core", "services", "domains", "ops", "governance")
$docsPath = Join-Path $root 'docs'
$reportPath = Join-Path $docsPath '_analysis_code_doc_map.csv'

$results = New-Object System.Collections.Generic.List[object]

$frozen = @{
    'ARCHITECTURE_FROZEN.md' = @('architecture', 'service', 'microservice', 'domain', 'design')
    'DOMAIN_MODEL_FROZEN.md' = @('domain', 'business', 'entity', 'actor', 'procedure', 'rule')
    'GOVERNANCE_FROZEN.md' = @('governance', 'policy', 'decision', 'audit', 'compliance', 'approval')
    'RUNBOOK_FROZEN.md' = @('deploy', 'ops', 'incident', 'runbook', 'procedure', 'k8s', 'helm')
    'AI_RUNTIME_FROZEN.md' = @('ai', 'agent', 'agi', 'llm', 'runtime', 'sandbox', 'guardrail', 'security')
    'API_INTEGRATION_FROZEN.md' = @('api', 'contract', 'openapi', 'swagger', 'endpoint', 'integration')
}

foreach ($codeDir in $codeDirs) {
    $dirPath = Join-Path $root $codeDir
    if (-not (Test-Path $dirPath)) { continue }
    
    $files = Get-ChildItem -Path $dirPath -Recurse -File | Where-Object { 
        $_.Extension -in @('.py', '.ts', '.js', '.go', '.sql', '.yaml', '.yml', '.json') 
    }
    
    foreach ($file in $files) {
        try {
            $content = Get-Content -Path $file.FullName -Raw -ErrorAction SilentlyContinue
            if (-not $content) { continue }
            
            $contentLower = $content.ToLower()
            $relPath = [System.IO.Path]::GetRelativePath($root, $file.FullName)
            
            $matches = @()
            foreach ($frozenFile in $frozen.Keys) {
                $keywords = $frozen[$frozenFile]
                $keywordMatches = $keywords | Where-Object { $contentLower -match $_ } | Measure-Object
                if ($keywordMatches.Count -gt 0) {
                    $matches += $frozenFile
                }
            }
            
            if ($matches.Count -eq 0) {
                $matches = @("NO_MATCH")
            }
            
            $results.Add([PSCustomObject]@{
                CodeFile = $relPath
                Size = $file.Length
                Keywords = ($matches -join ',')
                FrozenSSOT = $matches[0]
            })
        }
        catch {
            Write-Warning "Error processing $($file.FullName): $_"
        }
    }
}

$results | Export-Csv -Path $reportPath -NoTypeInformation -Encoding UTF8
Write-Output "Code-docs map saved: $reportPath ($($results.Count) code files)"
