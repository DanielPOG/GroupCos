"""
web_scraper.py — Scraping del portal books.toscrape.com con Playwright.

La instancia del browser se reutiliza entre filas (principio de sesión única)
para evitar el costo de arrancar Chromium por cada orden.
"""

import logging
from dataclasses import dataclass

from playwright.sync_api import sync_playwright, Browser, Page, TimeoutError as PlaywrightTimeoutError

from config import SCRAPER_URL, SCRAPER_TIMEOUT

logger = logging.getLogger(__name__)


@dataclass
class DatosLibro:
    titulo: str
    precio: str
    disponibilidad: str


# ── Gestor de sesión reutilizable ─────────────────────────────────────────────

class ScraperSession:
    """
    Encapsula el ciclo de vida del browser Playwright.
    Se crea UNA vez al inicio del proceso y se cierra al final.

    Uso:
        with ScraperSession() as scraper:
            datos = scraper.obtener_libro(orden_id)
    """

    def __init__(self) -> None:
        self._playwright = None
        self._browser: Browser | None = None
        self._page: Page | None = None
        self._pagina_cargada: bool = False

    def __enter__(self) -> "ScraperSession":
        self._playwright = sync_playwright().start()
        self._browser = self._playwright.chromium.launch(headless=True)
        self._page = self._browser.new_page()
        logger.info("Browser Playwright iniciado")
        return self

    def __exit__(self, *_) -> None:
        if self._browser:
            self._browser.close()
        if self._playwright:
            self._playwright.stop()
        logger.info("Browser Playwright cerrado")

    def precargar_pagina(self) -> None:
        """
        Carga la página de scraping una sola vez antes del loop principal.
        Si falla, lo registra pero NO detiene el proceso —
        obtener_libro manejará el error por fila.
        """
        try:
            self._page.goto(SCRAPER_URL, timeout=SCRAPER_TIMEOUT * 1000)
            self._page.wait_for_selector("article.product_pod", timeout=SCRAPER_TIMEOUT * 1000)
            self._pagina_cargada = True
            logger.info("Página de scraping precargada: %s", SCRAPER_URL)
        except PlaywrightTimeoutError:
            self._pagina_cargada = False
            logger.warning("No se pudo precargar la página (timeout). Se intentará por fila.")
        except Exception as exc:  # noqa: BLE001
            self._pagina_cargada = False
            logger.warning("Error al precargar página: %s", exc)

    def obtener_libro(self, orden_id: int) -> DatosLibro:
        """
        Extrae título, precio y disponibilidad del libro en posición `orden_id % 20`.

        La posición es 0-indexed dentro de la primera página (20 libros).

        Args:
            orden_id: ID de la orden; determina la posición del libro.

        Returns:
            DatosLibro con los campos extraídos.
            En caso de error retorna un DatosLibro con valores "ERROR_WEB".
        """
        posicion = orden_id % 20
        logger.debug("Scraping orden_id=%d → posición=%d", orden_id, posicion)

        # Si la página nunca se cargó correctamente, no tiene sentido intentar
        # scraping — evita 13 × 15s de timeouts innecesarios
        if not self._pagina_cargada:
            logger.warning("Página no disponible, saltando scraping para orden_id=%d", orden_id)
            return DatosLibro("ERROR_WEB", "ERROR_WEB", "ERROR_WEB")

        try:
            # Navegar solo si no estamos ya en la página correcta
            if not self._page.url.startswith(SCRAPER_URL):
                self._page.goto(SCRAPER_URL, timeout=SCRAPER_TIMEOUT * 1000)
                # Espera explícita: el selector de artículos debe estar visible
                self._page.wait_for_selector("article.product_pod", timeout=SCRAPER_TIMEOUT * 1000)

            libros = self._page.query_selector_all("article.product_pod")

            if not libros or posicion >= len(libros):
                logger.warning("Posición %d fuera de rango (total libros: %d)", posicion, len(libros or []))
                return DatosLibro("ERROR_WEB", "ERROR_WEB", "ERROR_WEB")

            libro = libros[posicion]

            # Título: atributo 'title' del elemento <a> dentro de h3
            titulo_elem = libro.query_selector("h3 > a")
            titulo = titulo_elem.get_attribute("title") if titulo_elem else "N/A"

            # Precio: texto dentro de .price_color
            precio_elem = libro.query_selector(".price_color")
            precio = precio_elem.inner_text().strip() if precio_elem else "N/A"

            # Disponibilidad: texto dentro de .availability
            disp_elem = libro.query_selector(".availability")
            disponibilidad = disp_elem.inner_text().strip() if disp_elem else "N/A"

            logger.info(
                "orden_id=%d → libro='%s' precio=%s disp=%s",
                orden_id, titulo, precio, disponibilidad,
            )
            return DatosLibro(titulo=titulo, precio=precio, disponibilidad=disponibilidad)

        except PlaywrightTimeoutError:
            logger.error("Timeout al hacer scraping para orden_id=%d", orden_id)
            return DatosLibro("ERROR_WEB", "ERROR_WEB", "ERROR_WEB")

        except Exception as exc:  # noqa: BLE001
            logger.error("Error inesperado en scraping orden_id=%d: %s", orden_id, exc)
            return DatosLibro("ERROR_WEB", "ERROR_WEB", "ERROR_WEB")
