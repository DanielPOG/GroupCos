# Proyecto RPA — Consolidación de Órdenes

Bot Python que consolida el estado de órdenes comerciales desde tres fuentes:
archivo Excel de entrada, API REST y portal web.

## Requisitos

- Python 3.11+
- Chromium (instalado via Playwright)

## Instalación

```bash
# 1. Clonar / descomprimir el proyecto
cd proyecto_rpa

# 2. Crear entorno virtual
python -m venv .venv
source .venv/bin/activate        # Linux/Mac
.venv\Scripts\activate           # Windows

# 3. Instalar dependencias
pip install -r requirements.txt
playwright install chromium

# 4. Configurar variables de entorno
cp .env.example .env
# Editar .env si se necesitan valores distintos a los por defecto
```

## Ejecución

```bash
python main.py
```

El proceso genera:
- `reporte_final.xlsx` con las órdenes consolidadas
- `logs/proceso.log` con el log completo de ejecución

## Estructura del proyecto

```
proyecto_rpa/
├── main.py              ← orquestador principal
├── config.py            ← parámetros (rutas, URLs, timeouts)
├── modules/
│   ├── __init__.py
│   ├── excel_handler.py ← lectura/escritura Excel
│   ├── api_client.py    ← consumo API REST con reintentos
│   └── web_scraper.py   ← scraping con Playwright
├── logs/proceso.log     ← generado al ejecutar
├── requirements.txt
├── .env.example
└── README.md
```

## Tarea programada

### Linux (cron) — ejecutar cada día a las 6:00 AM

```bash
crontab -e
# Agregar:
0 6 * * * /ruta/al/.venv/bin/python /ruta/al/proyecto_rpa/main.py >> /ruta/logs/cron.log 2>&1
```

### Windows (Task Scheduler)

```powershell
schtasks /create /tn "RPA_Ordenes" /tr "C:\ruta\.venv\Scripts\python.exe C:\ruta\proyecto_rpa\main.py" /sc daily /st 06:00
```

## Tests

```bash
pytest tests/ -v
```
