# STOP ALL SERVICES – SAFE SHUTDOWN

$ErrorActionPreference = "Stop"

Write-Host "==> Stopping Cloudflare Tunnel"
docker compose -f docker/compose.cloudflare.yml down 2>$null

Write-Host "==> Stopping core services"
docker compose -f docker/compose.base.yml down

Write-Host "==> All services stopped"
