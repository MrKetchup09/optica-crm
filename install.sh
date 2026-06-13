#!/bin/bash
set -e
echo "=================================================="
echo "  Instalando Optica CRM"
echo "=================================================="

# Check docker
if ! command -v docker &> /dev/null; then
    echo "ERROR: Docker no esta instalado."
    exit 1
fi

# Create .env if not exists
if [ ! -f .env ]; then
    cp .env.example .env
    SECRET=$(python3 -c "import secrets; print(secrets.token_urlsafe(50))" 2>/dev/null || echo "change-me-$(date +%s)")
    sed -i "s/your-secret-key-here-change-in-production/$SECRET/" .env
    echo "Archivo .env creado. Edita la configuracion si es necesario."
fi

# Create log directory
mkdir -p logs

echo "Iniciando servicios Docker..."
docker compose up -d --build

echo ""
echo "Esperando que la base de datos este lista..."
sleep 10

echo ""
echo "=================================================="
echo "  Instalacion completada!"
echo "=================================================="
echo "  URL: http://localhost"
echo "  Usuario: admin@optica.com"
echo "  Password: Admin1234!"
echo "  IMPORTANTE: Cambia la contrasena al ingresar."
echo "=================================================="
