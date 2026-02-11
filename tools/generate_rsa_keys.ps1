# Generate RSA Keys for JWT Authentication
# Purpose: Create RS256 key pairs for auth-service JWT signing

Write-Host "═══════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "   RSA Key Generation for HCCVN-AI Auth Service" -ForegroundColor Cyan
Write-Host "═══════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host ""

$keysDir = "services\auth-service\app\keys\active"
$keyId = "hccvn-$(Get-Date -Format 'yyyyMMdd-HHmmss')"

# Create directory
if (!(Test-Path $keysDir)) {
    Write-Host "[1/5] Creating keys directory: $keysDir" -ForegroundColor Yellow
    New-Item -Path $keysDir -ItemType Directory -Force | Out-Null
    Write-Host "  ✓ Directory created" -ForegroundColor Green
} else {
    Write-Host "[1/5] Keys directory exists: $keysDir" -ForegroundColor Green
}

Write-Host ""

# Generate private key
Write-Host "[2/5] Generating RSA private key 2048-bit..." -ForegroundColor Yellow
$privateKeyPath = "$keysDir\private.pem"

# Use OpenSSL via Docker (most portable)
docker run --rm -v "${PWD}:/workspace" alpine/openssl genrsa -out "/workspace/$privateKeyPath" 2048 2>&1 | Out-Null

if ($LASTEXITCODE -eq 0) {
    Write-Host "  ✓ Private key generated: $privateKeyPath" -ForegroundColor Green
} else {
    Write-Host "  ✗ Failed to generate private key" -ForegroundColor Red
    exit 1
}

Write-Host ""

# Generate public key
Write-Host "[3/5] Extracting RSA public key..." -ForegroundColor Yellow
$publicKeyPath = "$keysDir\public.pem"

docker run --rm -v "${PWD}:/workspace" alpine/openssl rsa -in "/workspace/$privateKeyPath" -pubout -out "/workspace/$publicKeyPath" 2>&1 | Out-Null

if ($LASTEXITCODE -eq 0) {
    Write-Host "  ✓ Public key extracted: $publicKeyPath" -ForegroundColor Green
} else {
    Write-Host "  ✗ Failed to extract public key" -ForegroundColor Red
    exit 1
}

Write-Host ""

# Create key ID file
Write-Host "[4/5] Creating key ID file..." -ForegroundColor Yellow
$keyIdPath = "$keysDir\key_id.txt"
Set-Content -Path $keyIdPath -Value $keyId -NoNewline

Write-Host "  ✓ Key ID: $keyId" -ForegroundColor Green

Write-Host ""

# Verify files
Write-Host "[5/5] Verifying generated files..." -ForegroundColor Yellow

$files = @(
    @{Path="$privateKeyPath"; Name="Private Key"; Pattern="BEGIN RSA PRIVATE KEY"},
    @{Path="$publicKeyPath"; Name="Public Key"; Pattern="BEGIN PUBLIC KEY"},
    @{Path="$keyIdPath"; Name="Key ID"; Pattern=$keyId}
)

$allValid = $true
foreach ($file in $files) {
    if (Test-Path $file.Path) {
        $content = Get-Content $file.Path -Raw
        if ($content -match $file.Pattern) {
            Write-Host "  ✓ $($file.Name): Valid" -ForegroundColor Green
        } else {
            Write-Host "  ✗ $($file.Name): Invalid content" -ForegroundColor Red
            $allValid = $false
        }
    } else {
        Write-Host "  ✗ $($file.Name): File not found" -ForegroundColor Red
        $allValid = $false
    }
}

Write-Host ""

if ($allValid) {
    Write-Host "═══════════════════════════════════════════════" -ForegroundColor Green
    Write-Host "   RSA KEYS GENERATED SUCCESSFULLY" -ForegroundColor Green
    Write-Host "═══════════════════════════════════════════════" -ForegroundColor Green
    Write-Host ""
    Write-Host "Files created:" -ForegroundColor Cyan
    Write-Host "  - $privateKeyPath - 2048-bit RSA private key"
    Write-Host "  - $publicKeyPath - Public key for JWKS verification"
    Write-Host "  - $keyIdPath - Key ID: $keyId"
    Write-Host ""
    Write-Host "Next steps:" -ForegroundColor Yellow
    Write-Host "  1. Rebuild auth-service:"
    Write-Host "     docker compose -f ops\docker\compose.prod.yml build auth-service"
    Write-Host ""
    Write-Host "  2. Restart auth-service:"
    Write-Host "     docker compose -f ops\docker\compose.prod.yml up -d auth-service"
    Write-Host ""
    Write-Host "  3. Verify keys mounted:"
    Write-Host "     docker exec hccvn-auth-service ls -la /app/app/keys/active/"
    Write-Host ""
} else {
    Write-Host "═══════════════════════════════════════════════" -ForegroundColor Red
    Write-Host "   FAILED TO GENERATE KEYS" -ForegroundColor Red
    Write-Host "═══════════════════════════════════════════════" -ForegroundColor Red
    exit 1
}
