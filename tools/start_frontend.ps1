# Start Frontend Dev Server
Write-Host "`n=== Starting HCCVN-AI Frontend Dev Server ===" -ForegroundColor Cyan

# Check if already running
$viteProcess = Get-Process -Name "node" -ErrorAction SilentlyContinue | Where-Object {
    $_.Path -and $_.Path -like "*node.exe*"
}

if ($viteProcess) {
    Write-Host "Frontend dev server already running on PID: $($viteProcess.Id)" -ForegroundColor Yellow
    Write-Host "Open: http://localhost:5173/demo-auth" -ForegroundColor Green
    exit 0
}

# Navigate to frontend directory
Set-Location "D:\HCCVN-AI\services\frontend-web"

Write-Host "`nStarting Vite dev server..." -ForegroundColor Yellow
Write-Host "Press Ctrl+C to stop the server`n" -ForegroundColor Gray

# Start in current terminal (blocking)
npm run dev
