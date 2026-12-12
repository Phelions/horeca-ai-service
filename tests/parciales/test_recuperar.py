"""Pruebas parciales del componente recuperar en servicio.cadena."""

from servicio.cadena import recuperar


def test_riesgo_alto_trae_fragmento_aprobacion():
    fragmentos = recuperar("¿Qué acciones de riesgo alto requieren aprobación humana?")
    textos = [f["texto"] for f in fragmentos]
    assert len(textos) == 1
    assert "300 segundos" in textos[0]


def test_reintentos_trae_fragmento_cliente_http():
    fragmentos = recuperar("¿Cuántos reintentos hace ante TimeoutError?")
    assert len(fragmentos) == 1
    assert "3 veces" in fragmentos[0]["texto"]


def test_cotizacion_con_tilde_trae_fragmento_catalogo():
    fragmentos = recuperar("¿Cómo se calcula una cotización en el catálogo?")
    assert len(fragmentos) == 1
    assert "IVA del 19%" in fragmentos[0]["texto"]


def test_pregunta_fuera_del_corpus_no_trae_nada():
    assert recuperar("¿Cuál es la temperatura ideal para hornear croissants en París?") == []


def test_no_distingue_mayusculas():
    assert recuperar("COTIZACION") == recuperar("cotizacion")


def test_contrato_cada_fragmento_tiene_fuente_y_texto():
    for pregunta in ("aprobacion", "reintentos", "cotizacion y parser"):
        for fragmento in recuperar(pregunta):
            assert set(fragmento) == {"fuente", "texto"}
            assert all(isinstance(v, str) for v in fragmento.values())


def test_tilde_como_signo_suelto_se_trata_como_tilde():
    suelta = "¿C\u00f3mo se calcula una cotizaci\u006f\u0301n?"
    unida = "¿C\u00f3mo se calcula una cotizaci\u00f3n?"
    assert recuperar(suelta) == recuperar(unida) != []


def test_limitacion_lim_02_otro_idioma_y_sinonimos():
    """Documenta lo que no hace: ver LIM-02 en docs/limitaciones.md."""
    assert recuperar("return policy") == []
    assert recuperar("Cuanto tarda mi pedido?") == []
