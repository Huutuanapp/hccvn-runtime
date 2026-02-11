<#
=========================================================
HCCVN-AI – Enforce Repository Clean Script
---------------------------------------------------------
Purpose:
- Remove local/runtime artefacts
- Enforce clean repo structure
- Safe for local, pre-commit, CI

Author: Lucky Tran
=========================================================
#>

Write-Host "HCCVN-AI Repo Clean Enforcement Started..." -ForegroundColor Cyan

# --------------------------------------------------------
# 1. STOP ALL PYTHON PROCESSES (Windows-safe)
# --------------------------------------------------------
Write-Host "Stopping Python processes (if any)..." -ForegroundColor Yellow
Get-Process python -ErrorAction SilentlyContinue | Stop-Process -Force

# --------------------------------------------------------
# 2. REMOVE FORBIDDEN DIRECTORIES (NEVER COMMIT)
# --------------------------------------------------------
$forbiddenDirs = @(
    ".venv",
    "logs",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache"
)

foreach ($dir in $forbiddenDirs) {
    Get-ChildItem -Recurse -Directory -Filter $dir -ErrorAction SilentlyContinue |
    ForEach-Object {
        Write-Host "Removing directory: $($_.FullName)" -ForegroundColor Red
        Remove-Item $_.FullName -Recurse -Force -ErrorAction SilentlyContinue
    }
}

# --------------------------------------------------------
# 3. REMOVE FORBIDDEN FILES
# --------------------------------------------------------
$forbiddenFiles = @(
    ".env",
    ".env.production",
    ".env.production.secrets",
    "token.txt",
    "*.log"
)

foreach ($pattern in $forbiddenFiles) {
    Get-ChildItem -Recurse -File -Filter $pattern -ErrorAction SilentlyContinue |
    ForEach-Object {
        Write-Host "Removing file: $($_.FullName)" -ForegroundColor Red
        Remove-Item $_.FullName -Force -ErrorAction SilentlyContinue
    }
}

# --------------------------------------------------------
# 4. WARN ABOUT FORBIDDEN ROOT-LEVEL FOLDERS
# --------------------------------------------------------
$forbiddenRoot = @(
    "gateway",
    "infra",
    "docker",
    "cloudflared",
    "health",
    "audit"
)

foreach ($folder in $forbiddenRoot) {
    if (Test-Path $folder) {
        Write-Host "WARNING: Forbidden root folder detected -> $folder" -ForegroundColor Yellow
        Write-Host "Please move it to correct layer (services / ops / pipelines)" -ForegroundColor DarkYellow
    }
}

# --------------------------------------------------------
# 5. FINAL TREE SNAPSHOT
# --------------------------------------------------------
Write-Host "Generating clean tree snapshot..." -ForegroundColor Cyan
tree /F | Out-File -Encoding utf8 tree_REPO_CLEAN_FINAL.txt

Write-Host "Repo clean enforcement completed successfully." -ForegroundColor Green
Write-Host "Snapshot saved to tree_REPO_CLEAN_FINAL.txt" -ForegroundColor Green
