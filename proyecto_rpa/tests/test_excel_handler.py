"""
tests/test_excel_handler.py — Tests unitarios para excel_handler.
"""

import pytest
import pandas as pd
from pathlib import Path
from unittest.mock import patch, MagicMock

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from modules.excel_handler import leer_ordenes_pendientes, guardar_reporte


# ── Fixtures ──────────────────────────────────────────────────────────────────

@pytest.fixture
def df_valido():
    return pd.DataFrame([
        {"orden_id": 1, "cliente": "A", "monto": 100, "fecha_creacion": "2024-01-01", "estado_local": "pendiente"},
        {"orden_id": 2, "cliente": "B", "monto": 200, "fecha_creacion": "2024-01-02", "estado_local": "completado"},
        {"orden_id": 3, "cliente": "C", "monto": 300, "fecha_creacion": "2024-01-03", "estado_local": "pendiente"},
    ])

@pytest.fixture
def excel_temporal(tmp_path, df_valido):
    ruta = tmp_path / "ordenes.xlsx"
    df_valido.to_excel(ruta, index=False)
    return ruta


# ── Tests ─────────────────────────────────────────────────────────────────────

def test_filtra_solo_pendientes(excel_temporal):
    """Solo deben retornarse filas con estado_local == 'pendiente'."""
    resultado = leer_ordenes_pendientes(excel_temporal)
    assert len(resultado) == 2
    assert all(resultado["estado_local"] == "pendiente")


def test_todas_las_columnas_presentes(excel_temporal):
    """El DataFrame resultante debe tener todas las columnas originales."""
    columnas_esperadas = {"orden_id", "cliente", "monto", "fecha_creacion", "estado_local"}
    resultado = leer_ordenes_pendientes(excel_temporal)
    assert columnas_esperadas.issubset(set(resultado.columns))


def test_archivo_no_encontrado():
    """Debe lanzar FileNotFoundError si el archivo no existe."""
    with pytest.raises(FileNotFoundError):
        leer_ordenes_pendientes(Path("/ruta/inexistente/ordenes.xlsx"))


def test_columnas_faltantes(tmp_path):
    """Debe lanzar ValueError si faltan columnas requeridas."""
    df_incompleto = pd.DataFrame([{"orden_id": 1, "cliente": "A"}])
    ruta = tmp_path / "incompleto.xlsx"
    df_incompleto.to_excel(ruta, index=False)

    with pytest.raises(ValueError, match="Columnas faltantes"):
        leer_ordenes_pendientes(ruta)


def test_guardar_reporte(tmp_path, df_valido):
    """El reporte debe guardarse y poder releerse correctamente."""
    ruta_salida = tmp_path / "reporte.xlsx"
    guardar_reporte(df_valido, ruta_salida)

    assert ruta_salida.exists()
    df_leido = pd.read_excel(ruta_salida)
    assert len(df_leido) == len(df_valido)


def test_sin_pendientes(tmp_path):
    """Debe retornar DataFrame vacío si no hay pendientes."""
    df = pd.DataFrame([
        {"orden_id": 1, "cliente": "A", "monto": 100, "fecha_creacion": "2024-01-01", "estado_local": "completado"},
    ])
    ruta = tmp_path / "sin_pendientes.xlsx"
    df.to_excel(ruta, index=False)

    resultado = leer_ordenes_pendientes(ruta)
    assert resultado.empty
