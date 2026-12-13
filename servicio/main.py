"""Capa HTTP FastAPI de HORECA AI Service: endpoints tipados y documentación OpenAPI."""

import hmac
import os
from typing import Annotated

from fastapi import FastAPI, Header, HTTPException, Path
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
    401: {"model": ErrorRespuesta, "description": "Falta la clave del aprobador."},
    409: {"model": ErrorRespuesta, "description": "La orden ya existe y no fue rechazada."},
    422: {"model": ErrorRespuesta, "description": "Entrada invalida."},
}
ERRORES_RECURSO = {
    404: {"model": ErrorRespuesta, "description": "El recurso no existe."},
    422: {"model": ErrorRespuesta, "description": "Entrada invalida."},
}
ERRORES_DECISION = {
    401: {"model": ErrorRespuesta, "description": "Falta la clave del aprobador."},
    404: {"model": ErrorRespuesta, "description": "El recurso no existe."},
    409: {"model": ErrorRespuesta, "description": "La orden ya fue resuelta."},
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
    cuerpo = {
        "estado": "ok",
        "entorno": config.entorno(),
        "modelo": modelo,
    }
    if usar_real:
        # Con el modo real, informa si el índice Chroma se puede escribir (H-01 / H-10).
        cuerpo["indice"] = "escribible" if config.indice_escribible() else "sin_permisos"
    return cuerpo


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


def _aprobador_autorizado(clave: str | None) -> bool:
    """Si HORECA_CLAVE_APROBADOR está definida, exige la misma clave en X-Clave-Aprobador (H-09).

    Vacía (por omisión en la demo) las aprobaciones quedan abiertas, como se declara
    en el README. La comparación es de tiempo constante.
    """
    esperada = os.environ.get("HORECA_CLAVE_APROBADOR", "")
    if not esperada:
        return True
    return hmac.compare_digest((clave or "").encode("utf-8"), esperada.encode("utf-8"))


def _no_autorizado():
    return error(401, "no_autorizado", "Falta o no coincide la cabecera X-Clave-Aprobador.")


@app.post(
    "/aprobaciones",
    response_model=EstadoAprobacion,
    tags=["aprobaciones"],
    summary="Solicitar aprobación humana para emitir orden de compra",
    responses=ERRORES_APROBACIONES,
)
def crear_aprobacion(
    solicitud: SolicitudAprobacion,
    x_clave_aprobador: Annotated[
        str | None,
        Header(description="Clave del aprobador; solo se exige si HORECA_CLAVE_APROBADOR esta definida."),
    ] = None,
):
    """Registra una orden de compra en espera hasta recibir aprobación explícita."""
    if not _aprobador_autorizado(x_clave_aprobador):
        return _no_autorizado()
    try:
        resultado = logica.solicitar_aprobacion(
            solicitud.orden_id, solicitud.proveedor, solicitud.monto_clp
        )
    except logica.OrdenExistente as exc:
        return error(409, "orden_existente", str(exc))
    return EstadoAprobacion(**resultado)


@app.post(
    "/aprobaciones/{orden_id}",
    response_model=EstadoAprobacion,
    tags=["aprobaciones"],
    summary="Aprobar o rechazar una orden de compra pendiente",
    responses=ERRORES_DECISION,
)
def decidir_aprobacion(
    orden_id: Annotated[
        str,
        Path(pattern=r"^OC-\d{4}$", description="Identificador con formato OC-0000.", examples=["OC-2001"]),
    ],
    decision: DecisionAprobacion,
    x_clave_aprobador: Annotated[
        str | None,
        Header(description="Clave del aprobador; solo se exige si HORECA_CLAVE_APROBADOR esta definida."),
    ] = None,
):
    """Reanuda el grafo de supervisión humana de la orden indicada."""
    if not _aprobador_autorizado(x_clave_aprobador):
        return _no_autorizado()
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
