"""Pruebas de par y de cadena completa con dobles espia y simulado."""

from servicio.cadena import construir_prompt, ejecutar, recuperar


class ModeloEspia:
    """Guarda el prompt que recibe y devuelve una respuesta fija."""

    def __init__(self):
        self.prompts = []

    def generar(self, prompt):
        self.prompts.append(prompt)
        return "respuesta fija"


def test_recuperar_y_construir_prompt_se_entienden():
    pregunta = "¿Qué acciones de riesgo alto requieren aprobación humana?"
    prompt = construir_prompt(pregunta, recuperar(pregunta))
    assert "300 segundos" in prompt


def test_el_modelo_recibe_el_contexto_recuperado():
    espia = ModeloEspia()
    ejecutar("¿Cuántos reintentos hace ante TimeoutError?", modelo=espia)
    assert "3 veces" in espia.prompts[0]


def test_cadena_completa_con_el_modelo_simulado():
    texto, fuentes = ejecutar("¿Qué acciones de riesgo alto requieren aprobación humana?")
    assert "300 segundos" in texto
    assert fuentes == ["docs/limites_autonomia_agente.md"]


def test_una_pregunta_compuesta_recibe_las_dos_respuestas():
    texto, fuentes = ejecutar("¿Cuántos reintentos hace ante TimeoutError y qué requiere riesgo alto?")
    assert "3 veces" in texto
    assert "300 segundos" in texto
    assert fuentes == ["cliente.py", "docs/limites_autonomia_agente.md"]
