# BACKUP DATABASE (LOGICAL DUMP)

$timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
$backupDir = ".\data\backup"

if (!(Test-Path $backupDir)) {
    New-Item -ItemType Directory -Path $backupDir | Out-Null
}

Write-Host "==> Creating PostgreSQL backup"

docker exec hccvn-postgres `
  pg_dump -U $env:POSTGRES_USER $env:POSTGRES_DB `
  > "$backupDir\db_$timestamp.sql"

Write-Host "==> Backup saved to $backupDir"
