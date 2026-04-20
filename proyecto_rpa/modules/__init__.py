# Expone los módulos del paquete para imports limpios
from .excel_handler import leer_ordenes_pendientes, guardar_reporte
from .api_client import consultar_estado_orden
from .web_scraper import ScraperSession

__all__ = [
    "leer_ordenes_pendientes",
    "guardar_reporte",
    "consultar_estado_orden",
    "ScraperSession",
]
