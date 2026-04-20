"""
api_client.py — Consumo de la API REST con reintentos y manejo de errores.

Usa tenacity para reintentos exponenciales, evitando código repetitivo de loops.
"""

import logging
from typing import Any

import requests
from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
    before_sleep_log,
)

from config import API_BASE_URL, API_TIMEOUT, API_MAX_RETRIES

logger = logging.getLogger(__name__)

# ── Sesión reutilizable ──────────────────────────────────
_session = requests.Session()
_session.headers.update({"Accept": "application/json"})


@retry(
    retry=retry_if_exception_type(
        (requests.exceptions.Timeout, requests.exceptions.ConnectionError)
    ),
    stop=stop_after_attempt(API_MAX_RETRIES),
    wait=wait_exponential(multiplier=1, min=1, max=8),
    before_sleep=before_sleep_log(logger, logging.WARNING),
    reraise=True,
)
def _get_con_reintentos(url: str) -> dict[str, Any]:
    """
    Realiza GET con reintentos automáticos ante Timeout/ConnectionError.
    Lanza HTTPError sin reintentar en 4xx.
    """
    response = _session.get(url, timeout=API_TIMEOUT)
    response.raise_for_status()  # lanza HTTPError en 4xx/5xx
    return response.json()


def consultar_estado_orden(orden_id: int) -> str:
    """
    Consulta el estado de una orden en la API REST.

    Args:
        orden_id: ID de la orden a consultar.

    Returns:
        "Aprobada"   → completed = true
        "En revisión" → completed = false
        "Error_API"  → cualquier error de red o HTTP
    """
    url = f"{API_BASE_URL}/todos/{orden_id}"
    logger.debug("GET %s", url)

    try:
        data = _get_con_reintentos(url)
        estado = "Aprobada" if data.get("completed") else "En revisión"
        logger.info("orden_id=%d → estado_api=%s", orden_id, estado)
        return estado

    except requests.exceptions.HTTPError as exc:
        codigo = exc.response.status_code if exc.response is not None else "?"
        logger.warning("HTTP %s para orden_id=%d", codigo, orden_id)
        return "Error_API"

    except (requests.exceptions.Timeout, requests.exceptions.ConnectionError) as exc:
        logger.error("Error de red para orden_id=%d: %s", orden_id, exc)
        return "Error_API"

    except Exception as exc: 
        logger.error("Error inesperado para orden_id=%d: %s", orden_id, exc)
        return "Error_API"
