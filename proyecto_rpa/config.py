"""
config.py — Parámetros centralizados del proceso RPA.

Todas las constantes configurables viven aquí.
Nunca hardcodees URLs, rutas o credenciales directamente en los módulos.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()  # carga variables desde

# ── Rutas ────────────────────────────────────────────────────────────────────
BASE_DIR        = Path(__file__).parent
INPUT_FILE      = BASE_DIR / os.getenv("INPUT_FILE", "ordenes.xlsx")
OUTPUT_FILE     = BASE_DIR / os.getenv("OUTPUT_FILE", "reporte_final.xlsx")
LOG_FILE        = BASE_DIR / "logs" / "proceso.log"

# ── API REST ──────────────────────────────────────────────────────────────────
API_BASE_URL    = os.getenv("API_BASE_URL", "https://jsonplaceholder.typicode.com")
API_TIMEOUT     = int(os.getenv("API_TIMEOUT", "5"))       # segundos
API_MAX_RETRIES = int(os.getenv("API_MAX_RETRIES", "3"))

# ── Web scraping ──────────────────────────────────────────────────────────────
SCRAPER_URL     = os.getenv("SCRAPER_URL", "https://books.toscrape.com")
SCRAPER_TIMEOUT = int(os.getenv("SCRAPER_TIMEOUT", "15"))  # segundos → se multiplica al pasar a Playwright

# ── Filtros de negocio ────────────────────────────────────────────────────────
ESTADO_A_PROCESAR = "pendiente"
