"""
main.py — Orquestador principal del proceso RPA.

Responsabilidad: coordinar los módulos en el orden correcto.
NO contiene lógica de negocio; delega todo a los módulos especializados.
"""

import logging
import sys
from datetime import datetime, timezone

import pandas as pd

import config
from modules import (
    leer_ordenes_pendientes,
    guardar_reporte,
    consultar_estado_orden,
    ScraperSession,
)

# ── Logging ───────────────────────────────────────────────────────────────────

def configurar_logging() -> None:
    """Configura handlers de consola y archivo con el mismo formato."""
    config.LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

    fmt = "%(asctime)s [%(levelname)s] %(name)s — %(message)s"
    datefmt = "%Y-%m-%d %H:%M:%S"

    logging.basicConfig(
        level=logging.INFO,
        format=fmt,
        datefmt=datefmt,
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler(config.LOG_FILE, encoding="utf-8"),
        ],
    )

logger = logging.getLogger(__name__)


# ── Constantes de resultado ───────────────────────────────────────────────────
RESULTADO_OK        = "OK"
RESULTADO_ERROR_API = "ERROR_API"
RESULTADO_ERROR_WEB = "ERROR_WEB"


# ── Lógica principal ──────────────────────────────────────────────────────────

def procesar_orden(row: pd.Series, scraper: ScraperSession) -> dict:
    """
    Procesa una única orden: consulta API + scraping web.

    Nunca lanza excepción — cualquier fallo queda registrado en 'resultado'.
    Esto garantiza que el proceso no se detenga por una fila individual.

    Args:
        row:     Fila del DataFrame con los datos de la orden.
        scraper: Sesión de Playwright reutilizada entre llamadas.

    Returns:
        dict con todos los campos requeridos para el reporte.
    """
    orden_id = int(row["orden_id"])
    resultado = {
        # Columnas originales
        "orden_id":        orden_id,
        "cliente":         row["cliente"],
        "monto":           row["monto"],
        "fecha_creacion":  row["fecha_creacion"],
        "estado_local":    row["estado_local"],
        # Columnas nuevas
        "estado_api":      "Error_API",
        "titulo_libro":    "ERROR_WEB",
        "precio":          "ERROR_WEB",
        "disponibilidad":  "ERROR_WEB",
        "timestamp_proceso": datetime.now(timezone.utc).isoformat(),
        "resultado":       RESULTADO_ERROR_API,
    }

    # ── Paso 1: API REST ──────────────────────────────────────────────────────
    estado_api = consultar_estado_orden(orden_id)
    resultado["estado_api"] = estado_api

    tiene_error_api = estado_api == "Error_API"

    # ── Paso 2: Web scraping ──────────────────────────────────────────────────
    datos_libro = scraper.obtener_libro(orden_id)
    resultado["titulo_libro"]   = datos_libro.titulo
    resultado["precio"]         = datos_libro.precio
    resultado["disponibilidad"] = datos_libro.disponibilidad

    tiene_error_web = datos_libro.titulo == "ERROR_WEB"

    # ── Paso 3: Determinar resultado final ────────────────────────────────────
    if tiene_error_api:
        resultado["resultado"] = RESULTADO_ERROR_API
    elif tiene_error_web:
        resultado["resultado"] = RESULTADO_ERROR_WEB
    else:
        resultado["resultado"] = RESULTADO_OK

    return resultado


def main() -> None:
    configurar_logging()
    inicio = datetime.now(timezone.utc)
    logger.info("=" * 60)
    logger.info("INICIO DEL PROCESO RPA — %s", inicio.isoformat())
    logger.info("=" * 60)

    # ── 1. Leer Excel de entrada ──────────────────────────────────────────────
    try:
        df_pendientes = leer_ordenes_pendientes(config.INPUT_FILE, config.ESTADO_A_PROCESAR)
    except (FileNotFoundError, PermissionError, ValueError) as exc:
        logger.critical("No se puede continuar sin el archivo de entrada: %s", exc)
        sys.exit(1)

    if df_pendientes.empty:
        logger.warning("No hay órdenes pendientes. El proceso termina sin generar reporte.")
        sys.exit(0)

    # ── 2. Procesar cada orden ────────────────────────────────────────────────
    resultados = []
    exitosos   = 0
    fallidos   = 0

    with ScraperSession() as scraper:
        scraper.precargar_pagina()

        for _, row in df_pendientes.iterrows():
            fila = procesar_orden(row, scraper)
            resultados.append(fila)

            if fila["resultado"] == RESULTADO_OK:
                exitosos += 1
            else:
                fallidos += 1

    # ── 3. Guardar reporte ────────────────────────────────────────────────────
    df_reporte = pd.DataFrame(resultados)

    try:
        guardar_reporte(df_reporte, config.OUTPUT_FILE)
    except PermissionError as exc:
        logger.critical("No se pudo guardar el reporte: %s", exc)
        sys.exit(1)

    # ── 4. Resumen final ──────────────────────────────────────────────────────
    fin      = datetime.now(timezone.utc)
    duracion = (fin - inicio).total_seconds()

    logger.info("=" * 60)
    logger.info("RESUMEN FINAL")
    logger.info("  Órdenes procesadas : %d", len(resultados))
    logger.info("  Exitosas (OK)       : %d", exitosos)
    logger.info("  Con errores         : %d", fallidos)
    logger.info("  Duración            : %.1f s", duracion)
    logger.info("  Reporte generado    : %s", config.OUTPUT_FILE)
    logger.info("=" * 60)


if __name__ == "__main__":
    main()
