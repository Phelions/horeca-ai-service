"""Contratos de frontera entre componentes de la cadena HORECA (Unidad 3.4)."""

from pydantic import BaseModel, ConfigDict, TypeAdapter, ValidationError


class ContratoIncumplido(Exception):
    """Un componente entrego algo distinto de lo que prometio."""


class Fragmento(BaseModel):
    """Estructura esperada para cada fragmento recuperado del corpus HORECA."""

    model_config = ConfigDict(extra="forbid")
    fuente: str
    texto: str


def exigir(tipo, valor, componente: str) -> None:
    """Comprueba que valor cumple el tipo o falla nombrando al culpable sin filtrar datos."""
    try:
        TypeAdapter(tipo).validate_python(valor)
    except ValidationError as error:
        problemas = "; ".join(
            f"{'.'.join(str(p) for p in e['loc']) or 'valor'}: {e['msg']}"
            for e in error.errors()
        )
        mensaje = f"{componente} no cumple su contrato: {problemas}"
        raise ContratoIncumplido(mensaje) from None
