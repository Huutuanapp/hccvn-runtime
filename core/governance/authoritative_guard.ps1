$ErrorActionPreference = "Stop"
$ROOT = Resolve-Path "$PSScriptRoot/../.."

Write-Host "🔒 AUTHORITATIVE STRUCTURE ENFORCER" -ForegroundColor Red

# =========================
# 1. FRONTEND LOCATION
# =========================
Get-ChildItem "$ROOT/services" -Recurse -Directory | Where-Object {
  $_.Name -match "frontend|web|ui"
} | ForEach-Object {
  Write-Error "❌ FRONTEND FOUND IN services/: $($_.FullName)"
}

if (-not (Test-Path "$ROOT/frontend-web/package.json")) {
  Write-Error "❌ frontend-web missing or invalid (package.json not found)"
}

# =========================
# 2. BLOCK ROOT GARBAGE
# =========================
Get-ChildItem $ROOT -File | Where-Object {
  $_.Extension -in ".md",".log",".txt",".json" -and
  $_.Name -notin @("README.md","openapitools.json","policy_openapi.json")
} | ForEach-Object {
  Write-Error "❌ Forbidden file at repo root: $($_.Name)"
}

# =========================
# 3. DOCKER FILE LOCATION
# =========================
Get-ChildItem $ROOT -Recurse -Include docker*,Dockerfile* | ForEach-Object {
  if ($_.FullName -notmatch "ops/docker|services/.*/Dockerfile|frontend-web/Dockerfile") {
    Write-Error "❌ Docker file in wrong location: $($_.FullName)"
  }
}

# =========================
# 4. BLOCK REPORT / PHASE FILES
# =========================
Get-ChildItem $ROOT -Recurse -Include "PHASE_*.md","*_SUMMARY.md","*_REPORT.md","*.test*.json" | ForEach-Object {
  Write-Error "❌ Forbidden artefact committed: $($_.FullName)"
}

Write-Host "✅ STRUCTURE VERIFIED – AUTHORITATIVE MODE" -ForegroundColor Green
