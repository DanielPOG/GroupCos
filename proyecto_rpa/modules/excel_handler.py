"""
excel_handler.py — Lectura y escritura de archivos Excel.

Responsabilidad única: todo lo relacionado con pandas/openpyxl.
"""

import logging
from pathlib import Path

import pandas as pd

logger = logging.getLogger(__name__)


def leer_ordenes_pendientes(ruta: Path, estado: str = "pendiente") -> pd.DataFrame:
    """
    Lee el Excel de entrada y retorna únicamente las filas con el estado indicado.

    Args:
        ruta:   Ruta al archivo ordenes.xlsx.
        estado: Valor de estado_local a filtrar (default "pendiente").

    Returns:
        DataFrame filtrado y listo para procesar.

    Raises:
        FileNotFoundError: si el archivo no existe.
        PermissionError:   si no hay permisos de lectura.
        ValueError:        si las columnas esperadas no están presentes.
    """
    columnas_requeridas = {"orden_id", "cliente", "monto", "fecha_creacion", "estado_local"}

    try:
        df = pd.read_excel(ruta, engine="openpyxl")
        logger.info("Archivo leído: %s  |  Total filas: %d", ruta.name, len(df))
    except FileNotFoundError:
        logger.error("Archivo no encontrado: %s", ruta)
        raise
    except PermissionError:
        logger.error("Sin permisos para leer: %s", ruta)
        raise

    # Validación de esquema
    faltantes = columnas_requeridas - set(df.columns)
    if faltantes:
        raise ValueError(f"Columnas faltantes en el Excel: {faltantes}")

    pendientes = df[df["estado_local"] == estado].copy()
    logger.info("Filas con estado='%s': %d", estado, len(pendientes))
    return pendientes


def guardar_reporte(df: pd.DataFrame, ruta: Path) -> None:
    """
    Persiste el DataFrame consolidado en un archivo Excel.

    Args:
        df:   DataFrame con todas las columnas del reporte.
        ruta: Ruta de salida para reporte_final.xlsx.

    Raises:
        PermissionError: si el archivo está abierto o sin permisos.
    """
    try:
        # Asegurar que el directorio padre exista
        ruta.parent.mkdir(parents=True, exist_ok=True)

        with pd.ExcelWriter(ruta, engine="openpyxl") as writer:
            df.to_excel(writer, index=False, sheet_name="Reporte")

        logger.info("Reporte guardado: %s  |  Filas: %d", ruta.name, len(df))
    except PermissionError:
        logger.error("No se puede escribir en: %s — ¿está abierto el archivo?", ruta)
        raise
