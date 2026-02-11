# VERIFY SYSTEM HEALTH

Write-Host "==> Docker containers status"
docker ps

Write-Host "`n==> Network check"
docker network ls | Select-String hccvn

Write-Host "`n==> Cloudflared status"
docker ps | Select-String cloudflared

Write-Host "`n==> Verification complete"
