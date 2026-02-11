# ==============================================================================
# 📄 GET CURRENT TOTP - Real-time Code Generator
# EN: Generate current TOTP code for testing
# VI: Tạo mã TOTP hiện tại để test
# ==============================================================================

param(
    [string]$Secret = "SMF5XRKSENWTIPP5IKUSYS45ZVHJSTBR",
    [switch]$Watch
)

Write-Host @"

╔═══════════════════════════════════════════════════════════════════════════╗
║                    🔐 TOTP CODE GENERATOR                                ║
╚═══════════════════════════════════════════════════════════════════════════╝

"@ -ForegroundColor Cyan

Write-Host "🔑 Secret: $Secret" -ForegroundColor Yellow
Write-Host ""

if ($Watch) {
    Write-Host "👁️  Watch mode: Press Ctrl+C to stop" -ForegroundColor Green
    Write-Host ""
    
    while ($true) {
        # Get current TOTP code
        $code = docker exec hccvn-ai-auth-service-1 python -c "import pyotp; print(pyotp.TOTP('$Secret').now())"
        
        # Get time remaining until next code
        $currentTime = [int](Get-Date -UFormat %s)
        $timeRemaining = 30 - ($currentTime % 30)
        
        # Create progress bar
        $progress = "█" * ($timeRemaining) + "░" * (30 - $timeRemaining)
        
        # Color based on time remaining
        if ($timeRemaining -le 5) {
            $color = "Red"
            $status = "⚠️  EXPIRING"
        } elseif ($timeRemaining -le 10) {
            $color = "Yellow"
            $status = "⏰ SOON"
        } else {
            $color = "Green"
            $status = "✓ VALID"
        }
        
        # Clear line and print
        Write-Host "`r                                                                    `r" -NoNewline
        Write-Host "  Current Code: " -NoNewline -ForegroundColor White
        Write-Host $code -NoNewline -ForegroundColor $color
        Write-Host " [$progress] ${timeRemaining}s $status" -NoNewline -ForegroundColor $color
        
        Start-Sleep -Seconds 1
    }
} else {
    # Single code generation
    $code = docker exec hccvn_vn-auth-service-1 python -c "import pyotp; print(pyotp.TOTP('$Secret').now())"
    
    Write-Host "╔═══════════════════════════════════════════════════════════════════════════╗" -ForegroundColor Green
    Write-Host "║                                                                           ║" -ForegroundColor Green
    Write-Host "║                    Current TOTP Code: " -NoNewline -ForegroundColor Green
    Write-Host "$code" -NoNewline -ForegroundColor Cyan
    Write-Host "                          ║" -ForegroundColor Green
    Write-Host "║                                                                           ║" -ForegroundColor Green
    Write-Host "╚═══════════════════════════════════════════════════════════════════════════╝" -ForegroundColor Green
    
    Write-Host ""
    Write-Host "⏱️  Valid for: ~30 seconds" -ForegroundColor Yellow
    Write-Host "📱 Use this code in:" -ForegroundColor Yellow
    Write-Host "   - Authy app (if already setup)" -ForegroundColor Gray
    Write-Host "   - Browser MFA form" -ForegroundColor Gray
    Write-Host ""
    Write-Host "💡 Tip: Use -Watch flag to see real-time updates" -ForegroundColor Cyan
    Write-Host "   Example: .\tools\get_totp.ps1 -Watch" -ForegroundColor Gray
}

Write-Host ""
