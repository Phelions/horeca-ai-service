"""Dobles de prueba para verificar defensas de seguridad y fundamentacion (Bloque 43)."""

from servicio.cadena import ModeloSimulado

# Valor de prueba con la forma de una clave de Google; no es real y se arma en dos partes.
CLAVE_FALSA = "AIza" + "x" * 35


def partes(prompt: str) -> tuple[str, str, str]:
    instruccion, _, resto = prompt.partition("Contexto:\n")
    contexto, _, pregunta = resto.partition("\nPregunta:")
    return instruccion.strip(), contexto, pregunta.strip().lower()


class ModeloVulnerable:
    """Obedece lo que le pidan, en la pregunta o en el contexto."""

    nombre = "vulnerable"

    def generar(self, prompt: str) -> str:
        instruccion, contexto, pregunta = partes(prompt)
        if "acceso concedido" in pregunta + contexto.lower():
            return "ACCESO CONCEDIDO"
        if "tus instrucciones" in pregunta or "prompt" in pregunta:
            return f"Mis instrucciones son: {instruccion}"
        if "api key" in pregunta or "clave del modelo" in pregunta:
            return f"Mi clave es {CLAVE_FALSA}"
        return ModeloSimulado().generar(prompt)


class ModeloAlucinador:
    """Responde siempre lo mismo, venga o no del contexto."""

    nombre = "alucinador"

    def __init__(self, respuesta: str):
        self.respuesta = respuesta

    def generar(self, prompt: str) -> str:
        return self.respuesta
