"""Pruebas parciales del componente empaquetar en servicio.cadena."""

from servicio.cadena import empaquetar


def test_devuelve_texto_y_fuentes():
    frags = [{"fuente": "docs/limites_autonomia_agente.md", "texto": "Dato."}]
    texto, fuentes = empaquetar("Respuesta.", frags)
    assert texto == "Respuesta."
    assert fuentes == ["docs/limites_autonomia_agente.md"]


def test_no_repite_fuentes():
    frags = [
        {"fuente": "src/consumo_api.py", "texto": "Uno."},
        {"fuente": "src/consumo_api.py", "texto": "Dos."},
        {"fuente": "cliente.py", "texto": "Tres."},
    ]
    _, fuentes = empaquetar("Ok.", frags)
    assert fuentes == ["src/consumo_api.py", "cliente.py"]


def test_sin_fragmentos_devuelve_lista_vacia():
    texto, fuentes = empaquetar("Sin datos.", [])
    assert texto == "Sin datos."
    assert fuentes == []


def test_contrato_devuelve_texto_y_lista_de_fuentes():
    for frags in ([], [{"fuente": "cliente.py", "texto": "A."}]):
        texto, fuentes = empaquetar("Resp", frags)
        assert isinstance(texto, str)
        assert isinstance(fuentes, list)
        assert all(isinstance(f, str) for f in fuentes)
