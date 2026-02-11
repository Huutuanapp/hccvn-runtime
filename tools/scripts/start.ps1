# START ALL CORE SERVICES + CLOUDFLARE
# Idempotent – Safe for re-run

$ErrorActionPreference = "Stop"

Write-Host "==> Starting core services"

if (!(Test-Path ".\docker\compose.base.yml")) {
    throw "compose.base.yml not found"
}

docker compose `
  --env-file .env.production.secrets `
  -f docker/compose.base.yml `
  up -d

Write-Host "==> Core services started"

Write-Host "==> Starting Cloudflare Tunnel"

if (!(Test-Path ".\docker\compose.cloudflare.yml")) {
    throw "compose.cloudflare.yml not found"
}

docker compose `
  -f docker/compose.cloudflare.yml `
  up -d

Write-Host "==> All services up"
