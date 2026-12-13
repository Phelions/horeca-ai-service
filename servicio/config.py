"""Lectura perezosa de configuración y secretos desde variables de entorno (Unidad 3.3)."""

import os


class ConfiguracionIncompleta(Exception):
    """Falta una variable de entorno obligatoria."""


def entorno() -> str:
    """Dato de configuración no secreto con valor por omisión."""
    return os.environ.get("ENTORNO", "desarrollo")


def modelo_configurado() -> bool:
    """Indica si existe clave API de Gemini en el entorno sin exponer su valor."""
    return bool(os.environ.get("GEMINI_API_KEY"))


def clave_modelo() -> str:
    """Devuelve la clave API solo cuando se necesita, nunca al importar el módulo."""
    clave = os.environ.get("GEMINI_API_KEY")
    if not clave:
        raise ConfiguracionIncompleta(
            "Falta la variable de entorno GEMINI_API_KEY."
        )
    return clave


def indice_escribible() -> bool:
    """Indica si el proceso puede crear o escribir el índice Chroma del modo real."""
    from indexar_corpus import PERSIST_DIRECTORY

    ruta = PERSIST_DIRECTORY.rstrip("/\\") or "."
    if os.path.isdir(ruta):
        return os.access(ruta, os.W_OK | os.X_OK)
    padre = os.path.dirname(os.path.abspath(ruta))
    return os.access(padre, os.W_OK | os.X_OK)
