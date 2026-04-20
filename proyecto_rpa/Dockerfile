FROM python:3.12-slim

# Instalar dependencias del sistema para Playwright/Chromium
RUN apt-get update && apt-get install -y \
    wget \
    gnupg \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copiar e instalar dependencias Python primero (layer cache)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
RUN playwright install chromium
RUN playwright install-deps chromium

# Copiar código fuente
COPY . .

# Variables de entorno con valores por defecto (sobreescribibles en runtime)
ENV INPUT_FILE=ordenes.xlsx \
    OUTPUT_FILE=reporte_final.xlsx \
    API_BASE_URL=https://jsonplaceholder.typicode.com \
    API_TIMEOUT=5 \
    API_MAX_RETRIES=3 \
    SCRAPER_URL=https://books.toscrape.com \
    SCRAPER_TIMEOUT=15

CMD ["python", "main.py"]
