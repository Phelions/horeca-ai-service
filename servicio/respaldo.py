"""Punto de seleccion del modelo para permitir inyeccion de dobles en pruebas (Bloque 43)."""

from servicio.cadena import ModeloSimulado


def elegir_modelo():
    """Devuelve el modelo activo (por omision, ModeloSimulado sin red ni clave)."""
    return ModeloSimulado()
