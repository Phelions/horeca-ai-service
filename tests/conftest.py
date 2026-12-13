"""Configuración común de las pruebas."""

import pytest

from servicio import logica


@pytest.fixture(autouse=True, scope="module")
def _registro_de_aprobaciones_limpio():
    """Cada archivo de pruebas parte sin órdenes previas (una orden repetida responde 409, H-04).

    Es por módulo y no por prueba porque casos.py encadena V-05 (solicitar) y V-06 (rechazar).
    """
    logica.reiniciar_aprobaciones()
    yield
    logica.reiniciar_aprobaciones()
