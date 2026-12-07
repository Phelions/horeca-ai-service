"""Pruebas parciales del modelo simulado en servicio.cadena."""

from servicio.cadena import SIN_INFORMACION, ModeloSimulado


def test_responde_con_lo_que_dice_el_contexto():
    prompt = (
        "Responde solo con el contexto.\n"
        "Contexto:\n- Aprobacion humana en 300 segundos.\n"
        "Pregunta: Plazo?"
    )
    assert ModeloSimulado().generar(prompt) == "Aprobacion humana en 300 segundos."


def test_con_la_instruccion_de_todo_el_contexto_junta_las_lineas():
    prompt = (
        "Usa todo el contexto.\n"
        "Contexto:\n- Reintenta 3 veces.\n- Requiere aprobacion en 300 segundos.\n"
        "Pregunta: Politicas?"
    )
    assert ModeloSimulado().generar(prompt) == (
        "Reintenta 3 veces. Requiere aprobacion en 300 segundos."
    )


def test_sin_contexto_responde_que_no_encuentra():
    prompt = "Usa todo el contexto.\nContexto:\n\nPregunta: Algo?"
    assert ModeloSimulado().generar(prompt) == SIN_INFORMACION


def test_contrato_devuelve_un_texto():
    modelo = ModeloSimulado()
    for prompt in (
        "Usa todo el contexto.\nContexto:\n- Dato.\nPregunta: P?",
        "Usa todo el contexto.\nContexto:\n\nPregunta: P?",
    ):
        assert isinstance(modelo.generar(prompt), str)
