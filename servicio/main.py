"""Capa HTTP FastAPI de HORECA AI Service: endpoints tipados y documentación OpenAPI."""

import os
from typing import Annotated

from fastapi import FastAPI, HTTPException, Path
from fastapi.responses import JSONResponse

from servicio import config, logica
from servicio.errores import error, registrar
from servicio.esquemas import (
    Consulta,
    DecisionAprobacion,
    ErrorRespuesta,
    EstadoAprobacion,
    EstadoPedido,
    Respuesta,
    SolicitudAprobacion,
)

app = FastAPI(
    title="HORECA AI Service",
    version="0.2.0",
    description=(
        "API B2B para consultas sobre políticas/catálogos HORECA, aprobación humana "
        "de órdenes de compra y seguimiento de pedidos simulados."
    ),
)
registrar(app)

ERRORES_SALUD = {
    503: {"model": ErrorRespuesta, "description": "El modelo no esta disponible."},
}
ERRORES_VALIDACION = {
    422: {"model": ErrorRespuesta, "description": "Entrada invalida."},
    503: {"model": ErrorRespuesta, "description": "El modelo no esta disponible."},
}
ERRORES_APROBACIONES = {
    422: {"model": ErrorRespuesta, "description": "Entrada invalida."},
}
ERRORES_RECURSO = {
    404: {"model": ErrorRespuesta, "description": "El recurso no existe."},
    422: {"model": ErrorRespuesta, "description": "Entrada invalida."},
}


@app.get(
    "/salud",
    tags=["sistema"],
    summary="Comprobar el servicio",
    responses=ERRORES_SALUD,
)
def salud():
    """Verifica estado del servicio, entorno y disponibilidad de clave sin exponer secretos."""
    usar_real = os.environ.get("HORECA_USAR_API_REAL", "").lower() == "true"
    modelo = "configurado" if config.modelo_configurado() else "sin clave"
    if usar_real and not config.modelo_configurado():
        return JSONResponse(
            status_code=503,
            content={
                "estado": "error",
                "entorno": config.entorno(),
                "modelo": modelo,
                "motivo": "falta GEMINI_API_KEY",
            },
        )
    return {
        "estado": "ok",
        "entorno": config.entorno(),
        "modelo": modelo,
    }


@app.post(
    "/consulta",
    response_model=Respuesta,
    tags=["consultas"],
    summary="Consultar políticas y documentos HORECA",
    responses=ERRORES_VALIDACION,
)
def consultar(consulta: Consulta):
    """Recibe una pregunta HORECA y devuelve respuesta grounded, fuentes y trace_id."""
    if os.environ.get("HORECA_USAR_API_REAL", "").lower() == "true" and not config.modelo_configurado():
        return error(
            503,
            "modelo_no_disponible",
            "Falta GEMINI_API_KEY para usar el modelo real.",
        )
    texto, fuentes, trace_id = logica.responder(consulta.pregunta)
    return Respuesta(respuesta=texto, fuentes=fuentes, trace_id=trace_id)


@app.post(
    "/aprobaciones",
    response_model=EstadoAprobacion,
    tags=["aprobaciones"],
    summary="Solicitar aprobación humana para emitir orden de compra",
    responses=ERRORES_APROBACIONES,
)
def crear_aprobacion(solicitud: SolicitudAprobacion):
    """Registra una orden de compra en espera hasta recibir aprobación explícita."""
    resultado = logica.solicitar_aprobacion(
        solicitud.orden_id, solicitud.proveedor, solicitud.monto_clp
    )
    return EstadoAprobacion(**resultado)


@app.post(
    "/aprobaciones/{orden_id}",
    response_model=EstadoAprobacion,
    tags=["aprobaciones"],
    summary="Aprobar o rechazar una orden de compra pendiente",
    responses=ERRORES_RECURSO,
)
def decidir_aprobacion(
    orden_id: Annotated[
        str,
        Path(pattern=r"^OC-\d{4}$", description="Identificador con formato OC-0000.", examples=["OC-2001"]),
    ],
    decision: DecisionAprobacion,
):
    """Reanuda el grafo de supervisión humana de la orden indicada."""
    try:
        resultado = logica.resolver_aprobacion(orden_id, decision.aprobar)
    except ValueError as exc:
        raise HTTPException(409, str(exc)) from exc
    if resultado is None:
        raise HTTPException(404, f"No existe la orden {orden_id}.")
    return EstadoAprobacion(**resultado)


@app.get(
    "/pedidos/{pedido_id}",
    response_model=EstadoPedido,
    tags=["pedidos"],
    summary="Consultar el estado de un pedido B2B simulado",
    responses=ERRORES_RECURSO,
)
def consultar_pedido(
    pedido_id: Annotated[
        str,
        Path(pattern=r"^PED-\d{4}$", description="Identificador con formato PED-0000.", examples=["PED-1001"]),
    ],
):
    """Devuelve el estado del pedido según los datos simulados."""
    estado = logica.estado_pedido(pedido_id)
    if estado is None:
        raise HTTPException(404, f"No existe el pedido {pedido_id}.")
    return EstadoPedido(pedido_id=pedido_id, estado=estado)
