"""Pruebas parciales del componente construir_prompt en servicio.cadena."""

from servicio.cadena import construir_prompt


def test_el_prompt_incluye_la_pregunta_y_el_contexto():
    fragmentos = [{"fuente": "cliente.py", "texto": "Reintenta hasta 3 veces."}]
    prompt = construir_prompt("¿Cuántos reintentos?", fragmentos)
    assert "¿Cuántos reintentos?" in prompt
    assert "Reintenta hasta 3 veces." in prompt


def test_varios_fragmentos_van_uno_por_linea():
    fragmentos = [
        {"fuente": "a.py", "texto": "Primer fragmento."},
        {"fuente": "b.py", "texto": "Segundo fragmento."},
    ]
    prompt = construir_prompt("Pregunta", fragmentos)
    assert "- Primer fragmento.\n- Segundo fragmento." in prompt


def test_contexto_vacio_mantiene_etiquetas():
    prompt = construir_prompt("Pregunta sin datos", [])
    assert "Contexto:\n\nPregunta: Pregunta sin datos" in prompt


def test_contrato_el_prompt_es_un_texto():
    for frags in ([], [{"fuente": "x.py", "texto": "Dato."}]):
        assert isinstance(construir_prompt("Consulta", frags), str)
