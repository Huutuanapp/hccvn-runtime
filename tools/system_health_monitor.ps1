# =============================================================================
# 📄 Path: tools/system_health_monitor.ps1
# EN: Comprehensive system health monitoring dashboard
# VI: Dashboard giám sát sức khỏe hệ thống toàn diện
# =============================================================================

param(
    [switch]$Continuous,
    [int]$RefreshSeconds = 10
)

function Get-ServiceHealth {
    param($Name, $Url)
    
    try {
        $response = Invoke-RestMethod -Uri $Url -Method Get -TimeoutSec 5 -ErrorAction Stop
        return @{
            Name = $Name
            Status = "✅ Healthy"
            Details = $response
            StatusCode = 200
        }
    }
    catch {
        return @{
            Name = $Name
            Status = "❌ Unhealthy"
            Details = $_.Exception.Message
            StatusCode = 0
        }
    }
}

function Get-ContainerStatus {
    param($ContainerName)
    
    try {
        $info = docker inspect $ContainerName 2>$null | ConvertFrom-Json
        if ($info) {
            $state = $info[0].State
            $health = $info[0].State.Health
            
            $status = if ($health) { 
                switch ($health.Status) {
                    "healthy" { "✅ Healthy" }
                    "unhealthy" { "❌ Unhealthy" }
                    "starting" { "🔄 Starting" }
                    default { "⚠️ Unknown" }
                }
            } else {
                if ($state.Running) { "✅ Running" } else { "❌ Stopped" }
            }
            
            return @{
                Container = $ContainerName
                Status = $status
                Running = $state.Running
                Uptime = if ($state.StartedAt) { 
                    ((Get-Date) - [DateTime]$state.StartedAt).ToString("dd\.hh\:mm\:ss")
                } else { "N/A" }
            }
        }
    }
    catch {
        return @{
            Container = $ContainerName
            Status = "❌ Not Found"
            Running = $false
            Uptime = "N/A"
        }
    }
}

function Show-SystemHealth {
    Clear-Host
    
    Write-Host ""
    Write-Host "╔════════════════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
    Write-Host "║          🏥 HCCVN-AI System Health Monitor                         ║" -ForegroundColor Cyan
    Write-Host "║          Last Updated: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')              ║" -ForegroundColor Cyan
    Write-Host "╚════════════════════════════════════════════════════════════════════╝" -ForegroundColor Cyan
    Write-Host ""
    
    # Service Health Checks
    Write-Host "┌─ 🌐 Microservices Health ─────────────────────────────────────────┐" -ForegroundColor Green
    
    $services = @(
        @{ Name = "Auth Service"; Url = "http://localhost:8010/health" }
        @{ Name = "User Service"; Url = "http://localhost:8020/health" }
        @{ Name = "Data Service"; Url = "http://localhost:8002/health" }
        @{ Name = "Gateway Service"; Url = "http://localhost:8000/health" }
    )
    
    $healthResults = @()
    foreach ($service in $services) {
        $result = Get-ServiceHealth -Name $service.Name -Url $service.Url
        $healthResults += $result
        
        $nameFormatted = $service.Name.PadRight(20)
        $statusColor = if ($result.StatusCode -eq 200) { "Green" } else { "Red" }
        
        Write-Host "  $nameFormatted $($result.Status)" -ForegroundColor $statusColor
        if ($result.Details -and $result.Details.version) {
            Write-Host "    └─ Version: $($result.Details.version)" -ForegroundColor Gray
        }
    }
    
    Write-Host "└───────────────────────────────────────────────────────────────────┘" -ForegroundColor Green
    Write-Host ""
    
    # Container Status
    Write-Host "┌─ 🐳 Docker Containers ─────────────────────────────────────────────┐" -ForegroundColor Blue
    
    $containers = @(
        "hccvn-ai-nginx-1",
        "hccvn-ai-gateway-1",
        "hccvn-ai-auth-service-1",
        "hccvn-ai-user-service-1",
        "hccvn-ai-data-service-1",
        "hccvn-ai-postgres-1",
        "hccvn-ai-redis-1"
    )
    
    foreach ($container in $containers) {
        $status = Get-ContainerStatus -ContainerName $container
        $nameShort = $container -replace "hccvn-ai-", "" -replace "-1", ""
        $nameFormatted = $nameShort.PadRight(20)
        
        $statusColor = switch ($status.Status) {
            { $_ -like "*Healthy*" -or $_ -like "*Running*" } { "Green" }
            { $_ -like "*Starting*" } { "Yellow" }
            default { "Red" }
        }
        
        Write-Host "  $nameFormatted $($status.Status) (Uptime: $($status.Uptime))" -ForegroundColor $statusColor
    }
    
    Write-Host "└───────────────────────────────────────────────────────────────────┘" -ForegroundColor Blue
    Write-Host ""
    
    # Database Check
    Write-Host "┌─ 🗄️  Database Status ──────────────────────────────────────────────┐" -ForegroundColor Magenta
    
    try {
        $pgResult = docker exec hccvn-ai-postgres-1 psql -U hccvn -d hccvn_user -c "SELECT COUNT(*) FROM users;" 2>$null
        if ($LASTEXITCODE -eq 0) {
            Write-Host "  PostgreSQL              ✅ Connected" -ForegroundColor Green
            Write-Host "    └─ Databases: hccvn_auth, hccvn_user, hccvn_data" -ForegroundColor Gray
        } else {
            Write-Host "  PostgreSQL              ❌ Connection Failed" -ForegroundColor Red
        }
    }
    catch {
        Write-Host "  PostgreSQL              ❌ Connection Failed" -ForegroundColor Red
    }
    
    Write-Host "└───────────────────────────────────────────────────────────────────┘" -ForegroundColor Magenta
    Write-Host ""
    
    # Redis Check
    Write-Host "┌─ 🔴 Cache Status ──────────────────────────────────────────────────┐" -ForegroundColor Yellow
    
    try {
        $redisResult = docker exec hccvn-ai-redis-1 redis-cli PING 2>$null
        if ($redisResult -eq "PONG") {
            Write-Host "  Redis                   ✅ Connected" -ForegroundColor Green
            
            $keys = docker exec hccvn-ai-redis-1 redis-cli DBSIZE 2>$null
            if ($keys) {
                Write-Host "    └─ Cached Keys: $keys" -ForegroundColor Gray
            }
        } else {
            Write-Host "  Redis                   ❌ Connection Failed" -ForegroundColor Red
        }
    }
    catch {
        Write-Host "  Redis                   ❌ Connection Failed" -ForegroundColor Red
    }
    
    Write-Host "└───────────────────────────────────────────────────────────────────┘" -ForegroundColor Yellow
    Write-Host ""
    
    # System Resources
    Write-Host "┌─ 💻 System Resources ──────────────────────────────────────────────┐" -ForegroundColor Cyan
    
    try {
        $dockerStats = docker stats --no-stream --format "{{.Container}},{{.CPUPerc}},{{.MemUsage}}" 2>$null | 
                      Where-Object { $_ -match "hccvn-ai" } |
                      ForEach-Object {
                          $parts = $_ -split ","
                          @{
                              Container = $parts[0] -replace "hccvn-ai-", "" -replace "-1", ""
                              CPU = $parts[1]
                              Memory = $parts[2]
                          }
                      } | Select-Object -First 5
        
        foreach ($stat in $dockerStats) {
            $nameFormatted = $stat.Container.PadRight(20)
            Write-Host "  $nameFormatted CPU: $($stat.CPU.PadRight(8)) Memory: $($stat.Memory)" -ForegroundColor Gray
        }
    }
    catch {
        Write-Host "  Docker stats unavailable" -ForegroundColor Gray
    }
    
    Write-Host "└───────────────────────────────────────────────────────────────────┘" -ForegroundColor Cyan
    Write-Host ""
    
    # Summary
    $healthyCount = ($healthResults | Where-Object { $_.StatusCode -eq 200 }).Count
    $totalServices = $healthResults.Count
    
    $summaryColor = if ($healthyCount -eq $totalServices) { "Green" } else { "Yellow" }
    Write-Host "📊 Summary: $healthyCount/$totalServices services healthy" -ForegroundColor $summaryColor
    
    if ($Continuous) {
        Write-Host ""
        Write-Host "🔄 Refreshing in $RefreshSeconds seconds... (Press Ctrl+C to stop)" -ForegroundColor Gray
    }
}

# Main execution
if ($Continuous) {
    while ($true) {
        Show-SystemHealth
        Start-Sleep -Seconds $RefreshSeconds
    }
} else {
    Show-SystemHealth
}
