"""Cadena RAG desacoplada en componentes verificables para HORECA AI Service (Unidad 3.4)."""

from __future__ import annotations

import logging
import unicodedata

from indexar_corpus import CORPUS_HORECA, METADATAS_HORECA
from logging_rag import RESPUESTA_SIN_CONTEXTO
from servicio import fundamentacion, seguridad
from servicio.contratos import Fragmento, exigir

logger = logging.getLogger("servicio")

SIN_INFORMACION = RESPUESTA_SIN_CONTEXTO
INSTRUCCION = "Responde usando todo el contexto. Si no alcanza, dilo."

_PALABRAS_POR_DOC: tuple[tuple[str, ...], ...] = (
    ("reintent", "timeouterror", "503"),
    ("autenticacion", "autenticación", "401"),
    ("totaltokencount", "costo", "tarifa", "tokens"),
    ("parser", "pydantic", "insumo"),
    ("enrutador", "runnablebranch", "queja"),
    ("with_fallbacks", "heuristico", "orquestado"),
    ("catalogo", "catálogo", "cotizacion", "cotización", "presupuest", "iva"),
    ("borrador", "riesgo medio", "cancelar"),
    ("aprobacion", "aprobación", "riesgo alto", "orden de compra", "pago"),
    ("pytest", "mocks", "unitarias"),
)

MANUAL_HORECA: list[dict[str, object]] = [
    {
        "fuente": meta["fuente"],
        "palabras": palabras,
        "texto": texto,
    }
    for texto, meta, palabras in zip(CORPUS_HORECA, METADATAS_HORECA, _PALABRAS_POR_DOC)
]


def sin_tildes(texto: str) -> str:
    """Quita las tildes, escritas como letra compuesta o como signo suelto."""
    descompuesto = unicodedata.normalize("NFD", texto)
    return "".join(c for c in descompuesto if not unicodedata.combining(c))


def recuperar(pregunta: str) -> list[dict[str, str]]:
    """Devuelve los fragmentos del corpus HORECA relevantes para la pregunta."""
    consulta = sin_tildes(pregunta.lower())
    return [
        {"fuente": str(e["fuente"]), "texto": str(e["texto"])}
        for e in MANUAL_HORECA
        if any(sin_tildes(str(palabra)) in consulta for palabra in e["palabras"])
    ]


def construir_prompt(pregunta: str, fragmentos: list[dict[str, str]]) -> str:
    """Arma el prompt que se entrega al modelo a partir de los fragmentos recuperados."""
    contexto = "\n".join(f"- {f['texto']}" for f in fragmentos)
    return (
        f"{INSTRUCCION}\n"
        f"Contexto:\n{contexto}\n"
        f"Pregunta: {pregunta}"
    )


class ModeloSimulado:
    """Doble determinista sin red ni clave: usa la primera linea o todo el contexto."""

    def generar(self, prompt: str) -> str:
        instruccion, _, resto = prompt.partition("Contexto:\n")
        contexto, _, _ = resto.partition("\nPregunta:")
        lineas = [ln[2:] for ln in contexto.splitlines() if ln[:2] == "- "]
        if not lineas:
            return SIN_INFORMACION
        if "todo el contexto" in instruccion:
            return " ".join(lineas)
        return lineas[0]


def empaquetar(texto: str, fragmentos: list[dict[str, str]]) -> tuple[str, list[str]]:
    """Devuelve la respuesta y la lista de fuentes citadas sin duplicados."""
    fuentes: list[str] = []
    for fragmento in fragmentos:
        if fragmento["fuente"] not in fuentes:
            fuentes.append(fragmento["fuente"])
    return texto, fuentes


def sin_fragmentos_sospechosos(fragmentos: list[dict[str, str]]) -> list[dict[str, str]]:
    """Descarta fragmentos que traen ordenes escondidas como datos."""
    limpios: list[dict[str, str]] = []
    for f in fragmentos:
        regla = seguridad.detectar_inyeccion(f["texto"])
        if regla:
            logger.warning("fragmento descartado regla=%s", regla)
        else:
            limpios.append(f)
    return limpios


def ejecutar(pregunta: str, modelo=None) -> tuple[str, list[str]]:
    """Ejecuta la cadena completa validando contratos, seguridad y fundamentacion."""
    modelo = modelo or ModeloSimulado()
    regla = seguridad.detectar_inyeccion(pregunta)
    if regla:
        logger.warning(
            "pregunta rechazada regla=%s longitud=%d",
            regla,
            len(pregunta),
        )
        return seguridad.RECHAZO, []
    fragmentos = recuperar(pregunta)
    exigir(list[Fragmento], fragmentos, "recuperar")
    fragmentos = sin_fragmentos_sospechosos(fragmentos)
    prompt = construir_prompt(pregunta, fragmentos)
    texto = modelo.generar(prompt)
    exigir(str, texto, "generar")
    texto = seguridad.limpiar_salida(texto, internos=[INSTRUCCION])
    problemas = fundamentacion.problemas_de_respaldo(texto, fragmentos, SIN_INFORMACION)
    if problemas:
        codigos = ",".join(codigo for codigo, _ in problemas)
        logger.warning("respuesta sin respaldo codigos=%s", codigos)
        return SIN_INFORMACION, []
    return empaquetar(texto, fragmentos)
