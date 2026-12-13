"""Lógica de negocio del servicio HORECA AI Service sin dependencias HTTP (Unidad 3.2)."""

from __future__ import annotations

import os
import re
import time
import uuid
from typing import Any

from langchain_core.documents import Document

from grafo_supervision import (
    construir_grafo_supervision,
    iniciar_despliegue,
    nuevo_thread_id,
    resolver,
)
from logging_rag import (
    RESPUESTA_SIN_CONTEXTO,
    SYSTEM_PROMPT_HORECA_RAG,
    filtrar_documentos_sospechosos,
    huella,
    logger,
    trace_id_var,
)
from servicio import cadena, fundamentacion, respaldo, seguridad
from servicio.contratos import Fragmento, exigir

PEDIDOS_SIMULADOS: dict[str, str] = {
    "PED-1001": "en transito hacia restaurante, despacho en cadena de frio",
    "PED-1002": "entregado y recepcionado en bodega",
}

_GRAFO_APROBACIONES: Any = None
_APROBACIONES: dict[str, dict[str, Any]] = {}


def reiniciar_aprobaciones() -> None:
    """Vacía el registro en memoria (para pruebas y para generar ejemplos)."""
    _APROBACIONES.clear()


def _obtener_grafo_aprobaciones():
    """Inicializa de forma perezosa el grafo LangGraph HITL sin efectos al importar."""
    global _GRAFO_APROBACIONES
    if _GRAFO_APROBACIONES is None:
        _GRAFO_APROBACIONES = construir_grafo_supervision()
    return _GRAFO_APROBACIONES


def _recuperar_docs(pregunta: str) -> list[Document]:
    """Recupera fragmentos del corpus HORECA delegando en cadena.recuperar."""
    fragmentos = cadena.recuperar(pregunta)
    exigir(list[Fragmento], fragmentos, "recuperar")
    return [
        Document(page_content=f["texto"], metadata={"fuente": f["fuente"]})
        for f in fragmentos
    ]


class OrdenExistente(Exception):
    """La orden ya fue solicitada y no está rechazada: no se puede reabrir (H-04)."""


_CITAS = re.compile(r"\[\d{1,2}\]")
_NUMERACION = re.compile(r"^\s*\d{1,2}[.)]\s", re.M)
_FUENTES_CONSULTADAS = re.compile(r"\n?Fuentes consultadas:.*$", re.S)


def _demora_simulada() -> None:
    """Espera HORECA_DEMORA_SIMULADA_S segundos en modo simulado (0 por omisión).

    Sirve para ensayar el stack con la latencia de Gemini (6 a 9 s) sin gastar
    tokens, por ejemplo para comprobar el timeout de la interfaz (H-11).
    """
    try:
        segundos = float(os.getenv("HORECA_DEMORA_SIMULADA_S", "0") or 0)
    except ValueError:
        segundos = 0.0
    if segundos > 0:
        time.sleep(min(segundos, 60.0))


def _responder_real(pregunta: str, trace_id: str) -> tuple[str, list[str], str]:
    """Camino con Gemini real, con las mismas defensas que el simulado (H-02, H-12)."""
    from servicio_rag import responder_servicio

    res = responder_servicio(pregunta, usar_api_real=True)
    trace_real = res.get("trace_id", trace_id)
    fragmentos = res.get("fragmentos", [])
    texto = seguridad.limpiar_salida(
        res["respuesta"], internos=[cadena.INSTRUCCION, SYSTEM_PROMPT_HORECA_RAG]
    )
    if not res["fuentes"] or not fragmentos:
        # El modelo no citó ningún fragmento: se trata como abstención, sin fuentes.
        return cadena.SIN_INFORMACION, [], trace_real
    # Las marcas [n] y la línea de fuentes no son cifras del contenido.
    cuerpo = _NUMERACION.sub("", _FUENTES_CONSULTADAS.sub("", _CITAS.sub("", texto)))
    problemas = fundamentacion.problemas_de_respaldo(
        cuerpo, fragmentos, cadena.SIN_INFORMACION
    )
    if problemas:
        codigos = ",".join(codigo for codigo, _ in problemas)
        logger.warning("respuesta sin respaldo codigos=%s", codigos)
        return cadena.SIN_INFORMACION, [], trace_real
    return texto, res["fuentes"], trace_real


def responder(pregunta: str) -> tuple[str, list[str], str]:
    """Atiende una consulta HORECA con filtro anti-inyección, citas y trace_id aislado.

    El filtro de entrada corre antes de elegir el modelo, así una inyección
    nunca llega a Gemini ni consume tokens (H-02).
    """
    usar_real = os.getenv("HORECA_USAR_API_REAL", "").lower() == "true"
    trace_id = f"trace-{uuid.uuid4().hex[:8]}"
    token = trace_id_var.set(trace_id)
    try:
        logger.info(
            "consulta_recibida",
            extra={
                "datos": {
                    "evento": "consulta_recibida",
                    "pregunta_len": len(pregunta),
                    "pregunta_huella": huella(pregunta),
                }
            },
        )
        regla = seguridad.detectar_inyeccion(pregunta)
        if regla:
            logger.warning(
                "pregunta rechazada regla=%s longitud=%d",
                regla,
                len(pregunta),
            )
            return seguridad.RECHAZO, [], trace_id

        if usar_real:
            return _responder_real(pregunta, trace_id)

        _demora_simulada()
        documentos = _recuperar_docs(pregunta)
        limpios = filtrar_documentos_sospechosos(documentos)
        fragmentos = [
            {
                "fuente": str((d.metadata or {}).get("fuente") or "desconocida"),
                "texto": d.page_content,
            }
            for d in limpios
        ]
        exigir(list[Fragmento], fragmentos, "recuperar")
        fragmentos = cadena.sin_fragmentos_sospechosos(fragmentos)
        prompt = cadena.construir_prompt(pregunta, fragmentos)
        texto = respaldo.elegir_modelo().generar(prompt)
        exigir(str, texto, "generar")
        texto = seguridad.limpiar_salida(texto, internos=[cadena.INSTRUCCION])
        problemas = fundamentacion.problemas_de_respaldo(
            texto, fragmentos, cadena.SIN_INFORMACION
        )
        if problemas:
            codigos = ",".join(codigo for codigo, _ in problemas)
            logger.warning("respuesta sin respaldo codigos=%s", codigos)
            return cadena.SIN_INFORMACION, [], trace_id

        if not fragmentos:
            logger.warning(
                "sin_contexto_confiable",
                extra={
                    "datos": {
                        "evento": "sin_contexto_confiable",
                        "n_recuperados": len(documentos),
                        "n_descartados": len(documentos),
                    }
                },
            )
            return RESPUESTA_SIN_CONTEXTO, [], trace_id

        respuesta, fuentes = cadena.empaquetar(texto, fragmentos)
        logger.info(
            "consulta_completada",
            extra={
                "datos": {
                    "evento": "consulta_completada",
                    "docs_entrada": len(documentos),
                    "docs_limpios": len(limpios),
                }
            },
        )
        return respuesta, fuentes, trace_id
    finally:
        trace_id_var.reset(token)


def estado_pedido(pedido_id: str) -> str | None:
    """Devuelve el estado de un pedido simulado o None si no existe."""
    return PEDIDOS_SIMULADOS.get(pedido_id)


def solicitar_aprobacion(
    orden_id: str,
    proveedor: str,
    monto_clp: int,
) -> dict[str, Any]:
    """Inicia una compuerta HITL LangGraph para autorizar una orden de compra.

    Una orden pendiente o aprobada no se puede volver a solicitar: eso permitiría
    emitirla dos veces y perder el registro anterior (H-04). Solo una orden
    rechazada se puede volver a proponer.
    """
    previa = _APROBACIONES.get(orden_id)
    if previa is not None and previa["estado"] != "rechazada":
        raise OrdenExistente(
            f"La orden {orden_id} ya existe con estado {previa['estado']}."
        )
    app = _obtener_grafo_aprobaciones()
    huella_propuesta = huella(f"{orden_id}|{proveedor}|{monto_clp}")
    parcial, config = iniciar_despliegue(
        huella_propuesta,
        app=app,
        thread_id=nuevo_thread_id(orden_id.lower()),
    )
    if "__interrupt__" not in parcial:
        raise RuntimeError("El grafo de supervision no entro en pausa HITL.")

    registro = {
        "orden_id": orden_id,
        "estado": "pendiente_aprobacion",
        "emitida": False,
        "huella_propuesta": huella_propuesta,
        "config": config,
    }
    _APROBACIONES[orden_id] = registro
    return {
        "orden_id": orden_id,
        "estado": registro["estado"],
        "emitida": registro["emitida"],
        "huella_propuesta": huella_propuesta,
    }


def resolver_aprobacion(orden_id: str, aprobar: bool) -> dict[str, Any] | None:
    """Resuelve una orden pendiente mediante Command(resume=...) o retorna None si no existe."""
    registro = _APROBACIONES.get(orden_id)
    if registro is None:
        return None
    if registro["estado"] != "pendiente_aprobacion":
        raise ValueError(f"La orden {orden_id} ya fue resuelta como {registro['estado']}.")

    app = _obtener_grafo_aprobaciones()
    resultado = resolver(app, registro["config"], aprobar=aprobar)
    aprobada = bool(resultado.get("aprobado"))
    registro["estado"] = "aprobada" if aprobada else "rechazada"
    registro["emitida"] = aprobada
    return {
        "orden_id": orden_id,
        "estado": registro["estado"],
        "emitida": registro["emitida"],
        "huella_propuesta": registro["huella_propuesta"],
    }
