#!/bin/bash
# Script de despliegue para Railway
# Sistema Alvear Web

echo "🚀 Iniciando proceso de despliegue para Railway..."

# Verificar que estamos en el directorio correcto
if [ ! -f "app_modular.py" ]; then
    echo "❌ Error: No se encuentra app_modular.py"
    echo "   Asegúrate de ejecutar este script desde la raíz del proyecto"
    exit 1
fi

echo "✅ Archivos principales verificados"

# Verificar estructura de datos
echo "🔍 Verificando archivos de datos..."
if [ ! -d "data" ]; then
    echo "📁 Creando directorio data/"
    mkdir data
fi

if [ ! -f "data/stock.json" ]; then
    echo "📄 Creando stock.json"
    echo "{}" > data/stock.json
fi

if [ ! -f "data/umbrales_config.json" ]; then
    echo "📄 Creando umbrales_config.json"
    echo "{}" > data/umbrales_config.json
fi

echo "✅ Estructura de datos verificada"

# Verificar dependencias
echo "📦 Verificando requirements.txt..."
if [ -f "requirements.txt" ]; then
    echo "✅ requirements.txt encontrado"
    cat requirements.txt
else
    echo "❌ requirements.txt no encontrado"
    exit 1
fi

# Verificar Procfile
echo "⚙️ Verificando Procfile..."
if [ -f "Procfile" ]; then
    echo "✅ Procfile encontrado:"
    cat Procfile
else
    echo "❌ Procfile no encontrado"
    exit 1
fi

echo ""
echo "🎉 ¡Proyecto listo para despliegue en Railway!"
echo ""
echo "📋 Próximos pasos:"
echo "1. Subir el código a un repositorio Git"
echo "2. Conectar el repositorio con Railway"
echo "3. Railway detectará automáticamente el Procfile"
echo "4. El despliegue será automático"
echo ""
echo "🔗 Comandos Git sugeridos:"
echo "   git init"
echo "   git add ."
echo "   git commit -m 'Sistema Alvear Web - Módulo Depósito listo'"
echo "   git branch -M main"
echo "   git remote add origin <URL-DEL-REPOSITORIO>"
echo "   git push -u origin main"
echo ""
echo "📊 URLs importantes después del despliegue:"
echo "   / → Selector de módulos"
echo "   /deposito → Módulo de depósito"
echo "   /deposito/dashboard → Dashboard principal"
