# Script de despliegue para Railway - Windows PowerShell
# Sistema Alvear Web

Write-Host "🚀 Iniciando proceso de despliegue para Railway..." -ForegroundColor Green

# Verificar que estamos en el directorio correcto
if (-not (Test-Path "app_modular.py")) {
    Write-Host "❌ Error: No se encuentra app_modular.py" -ForegroundColor Red
    Write-Host "   Asegúrate de ejecutar este script desde la raíz del proyecto" -ForegroundColor Yellow
    exit 1
}

Write-Host "✅ Archivos principales verificados" -ForegroundColor Green

# Verificar estructura de datos
Write-Host "🔍 Verificando archivos de datos..." -ForegroundColor Cyan
if (-not (Test-Path "data")) {
    Write-Host "📁 Creando directorio data/" -ForegroundColor Yellow
    New-Item -ItemType Directory -Path "data"
}

if (-not (Test-Path "data/stock.json")) {
    Write-Host "📄 Creando stock.json" -ForegroundColor Yellow
    "{}" | Out-File -FilePath "data/stock.json" -Encoding UTF8
}

if (-not (Test-Path "data/umbrales_config.json")) {
    Write-Host "📄 Creando umbrales_config.json" -ForegroundColor Yellow
    "{}" | Out-File -FilePath "data/umbrales_config.json" -Encoding UTF8
}

Write-Host "✅ Estructura de datos verificada" -ForegroundColor Green

# Verificar dependencias
Write-Host "📦 Verificando requirements.txt..." -ForegroundColor Cyan
if (Test-Path "requirements.txt") {
    Write-Host "✅ requirements.txt encontrado" -ForegroundColor Green
    Get-Content "requirements.txt"
} else {
    Write-Host "❌ requirements.txt no encontrado" -ForegroundColor Red
    exit 1
}

# Verificar Procfile
Write-Host "⚙️ Verificando Procfile..." -ForegroundColor Cyan
if (Test-Path "Procfile") {
    Write-Host "✅ Procfile encontrado:" -ForegroundColor Green
    Get-Content "Procfile"
} else {
    Write-Host "❌ Procfile no encontrado" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "🎉 ¡Proyecto listo para despliegue en Railway!" -ForegroundColor Green
Write-Host ""
Write-Host "📋 Próximos pasos:" -ForegroundColor Cyan
Write-Host "1. Subir el código a un repositorio Git"
Write-Host "2. Conectar el repositorio con Railway"
Write-Host "3. Railway detectará automáticamente el Procfile"
Write-Host "4. El despliegue será automático"
Write-Host ""
Write-Host "🔗 Comandos Git sugeridos:" -ForegroundColor Yellow
Write-Host "   git init"
Write-Host "   git add ."
Write-Host "   git commit -m 'Sistema Alvear Web - Módulo Depósito listo'"
Write-Host "   git branch -M main"
Write-Host "   git remote add origin <URL-DEL-REPOSITORIO>"
Write-Host "   git push -u origin main"
Write-Host ""
Write-Host "📊 URLs importantes después del despliegue:" -ForegroundColor Magenta
Write-Host "   / → Selector de módulos"
Write-Host "   /deposito → Módulo de depósito"
Write-Host "   /deposito/dashboard → Dashboard principal"
