"""
tests/test_api_client.py — Tests unitarios para api_client.
"""

import pytest
from unittest.mock import patch, MagicMock
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

import requests
from modules.api_client import consultar_estado_orden


def _mock_response(json_data: dict, status: int = 200):
    """Helper para crear respuestas mock de requests."""
    mock = MagicMock()
    mock.json.return_value = json_data
    mock.status_code = status
    mock.raise_for_status = MagicMock()
    if status >= 400:
        mock.raise_for_status.side_effect = requests.exceptions.HTTPError(response=mock)
    return mock


# ── Tests ─────────────────────────────────────────────────────────────────────

@patch("modules.api_client._session")
def test_completed_true_retorna_aprobada(mock_session):
    """completed=true debe mapear a 'Aprobada'."""
    mock_session.get.return_value = _mock_response({"completed": True, "id": 1})
    resultado = consultar_estado_orden(1)
    assert resultado == "Aprobada"


@patch("modules.api_client._session")
def test_completed_false_retorna_en_revision(mock_session):
    """completed=false debe mapear a 'En revisión'."""
    mock_session.get.return_value = _mock_response({"completed": False, "id": 2})
    resultado = consultar_estado_orden(2)
    assert resultado == "En revisión"


@patch("modules.api_client._session")
def test_timeout_retorna_error_api(mock_session):
    """Timeout de red debe retornar 'Error_API' sin propagar excepción."""
    mock_session.get.side_effect = requests.exceptions.Timeout()
    resultado = consultar_estado_orden(99)
    assert resultado == "Error_API"


@patch("modules.api_client._session")
def test_connection_error_retorna_error_api(mock_session):
    """Error de conexión debe retornar 'Error_API'."""
    mock_session.get.side_effect = requests.exceptions.ConnectionError()
    resultado = consultar_estado_orden(99)
    assert resultado == "Error_API"


@patch("modules.api_client._session")
def test_404_retorna_error_api(mock_session):
    """HTTP 404 no debe reintentarse y debe retornar 'Error_API'."""
    mock_response = _mock_response({}, status=404)
    mock_session.get.return_value = mock_response
    resultado = consultar_estado_orden(9999)
    assert resultado == "Error_API"
