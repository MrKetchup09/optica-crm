# Optica CRM - Script de instalacion para Windows
Write-Host "==================================================" -ForegroundColor Cyan
Write-Host "  Instalando Optica CRM" -ForegroundColor Cyan
Write-Host "==================================================" -ForegroundColor Cyan

# Check Docker
if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    Write-Host "ERROR: Docker no esta instalado." -ForegroundColor Red
    exit 1
}

# Create .env
if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host ".env creado. Edita la configuracion si es necesario." -ForegroundColor Yellow
}

# Create log dir
New-Item -ItemType Directory -Force -Path "logs" | Out-Null

Write-Host "Iniciando servicios Docker..." -ForegroundColor Green
docker compose up -d --build

Write-Host ""
Write-Host "Esperando base de datos..." -ForegroundColor Yellow
Start-Sleep -Seconds 15

Write-Host ""
Write-Host "==================================================" -ForegroundColor Green
Write-Host "  Instalacion completada!" -ForegroundColor Green
Write-Host "==================================================" -ForegroundColor Green
Write-Host "  URL: http://localhost" -ForegroundColor White
Write-Host "  Usuario: admin@optica.com" -ForegroundColor White
Write-Host "  Password: Admin1234!" -ForegroundColor White
Write-Host "  IMPORTANTE: Cambia la contrasena al ingresar." -ForegroundColor Yellow
Write-Host "==================================================" -ForegroundColor Green
