# Optica CRM/ERP - Sistema de Gestion Integral

Sistema completo de gestion para cadenas de opticas con multiples sucursales. Desarrollado con Django 5, PostgreSQL, Docker y funciona completamente offline.

## Caracteristicas

- **Multi-sucursal**: Inventario, ventas y reportes independientes por sucursal
- **Punto de Venta (POS)**: Interfaz intuitiva con busqueda de clientes y productos en tiempo real
- **Historial Clinico**: Registro permanente de examenes visuales por paciente
- **Facturacion PDF**: Generacion automatica con QR, numeracion y almacenamiento
- **Agenda de Citas**: Calendario mensual con estados y notificaciones
- **Inventario**: Kardex, transferencias inter-sucursal con flujo de aprobacion
- **Reportes**: Ventas e inventario exportables a Excel
- **Auditoria**: Registro completo de acciones y accesos
- **Branding**: Logo, colores y datos configurables desde la interfaz
- **Seguridad**: CSRF, bloqueo por intentos fallidos, roles granulares

## Roles de Usuario

| Rol | Descripcion |
|-----|-------------|
| Super Administrador | Acceso total al sistema |
| Administrador General | Todas las sucursales |
| Administrador de Sucursal | Solo su sucursal |
| Optometrista | Examenes y citas |
| Vendedor | POS y clientes |
| Recepcion | Citas y clientes |

## Instalacion Rapida

### Linux / Mac
```bash
git clone <repositorio>
cd optica_crm
chmod +x install.sh
./install.sh
```

### Windows (PowerShell como Administrador)
```powershell
cd optica_crm
.\install.ps1
```

### Manual
```bash
cp .env.example .env
# Editar .env con tus datos
docker compose up -d --build
```

## Acceso
- URL: http://localhost
- Usuario: admin@optica.com
- Password: Admin1234!
- **Cambia la contrasena en el primer acceso**

## Arquitectura

```
optica_crm/
├── core/              # Modelos base y context processors
├── accounts/          # Usuarios, roles, autenticacion
├── branches/          # Gestion de sucursales
├── customers/         # Clientes
├── optometry/         # Examenes visuales e historial clinico
├── inventory/         # Productos, stock, transferencias
├── sales/             # Punto de venta
├── billing/           # Facturacion y PDFs
├── appointments/      # Agenda y citas
├── reports/           # Reportes y exportacion
├── settings_app/      # Configuracion y branding
├── audit/             # Auditoria de seguridad
├── dashboard/         # Panel principal
├── templates/         # Templates HTML
├── static/            # CSS, JS (Bootstrap y FontAwesome locales)
├── nginx/             # Configuracion Nginx
├── scripts/           # Scripts de backup
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

## Configuracion de Produccion

Editar `.env`:
```env
SECRET_KEY=una-clave-secreta-muy-larga-y-segura
DEBUG=False
ALLOWED_HOSTS=tu-dominio.com,www.tu-dominio.com
DB_PASSWORD=password-seguro
```

## Backups

El servicio `backup` en Docker crea respaldos automaticos diarios en `/volumes/backups/`.

Backup manual:
```bash
docker exec optica_db pg_dump -U optica_user optica_crm > backup.sql
```

Restaurar:
```bash
docker exec -i optica_db psql -U optica_user optica_crm < backup.sql
```

## Tecnologias

- **Backend**: Django 5.0, Python 3.12
- **Base de datos**: PostgreSQL 16
- **Frontend**: Bootstrap 5 (local), FontAwesome (local)
- **PDF**: ReportLab
- **Excel**: openpyxl
- **Servidor**: Gunicorn + Nginx
- **Contenedores**: Docker + Docker Compose
- **Archivos estaticos**: WhiteNoise
