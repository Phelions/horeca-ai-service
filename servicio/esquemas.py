"""Contratos de entrada y salida en Pydantic para la API de HORECA AI Service."""

from pydantic import BaseModel, ConfigDict, Field


class Consulta(BaseModel):
    """Solicitud de consulta sobre políticas, catálogos o operación HORECA."""

    # extra="forbid": un campo de más es 422 y no se paga en tokens (H-10).
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    pregunta: str = Field(
        min_length=3,
        max_length=500,
        description="Pregunta del ejecutivo HORECA, entre 3 y 500 caracteres.",
        examples=["¿Qué acciones de alto riesgo requieren aprobación humana?"],
    )


class Respuesta(BaseModel):
    """Respuesta generada con sus documentos de respaldo y trazabilidad."""

    respuesta: str = Field(
        description="Texto de la respuesta grounded en el corpus HORECA o abstención explícita."
    )
    fuentes: list[str] = Field(
        description="Documentos que respaldan la respuesta; vacía si no hay evidencia verificada."
    )
    trace_id: str = Field(
        description="Identificador único de correlación en los logs JSON del servicio."
    )


class SolicitudAprobacion(BaseModel):
    """Solicitud para iniciar supervisión humana antes de emitir una orden de compra."""

    model_config = ConfigDict(str_strip_whitespace=True)

    orden_id: str = Field(
        pattern=r"^OC-\d{4}$",
        description="Identificador de orden de compra con formato OC-0000.",
        examples=["OC-2001"],
    )
    proveedor: str = Field(
        min_length=2,
        max_length=120,
        description="Nombre del proveedor mayorista B2B.",
        examples=["Lácteos del Valle Mayorista"],
    )
    monto_clp: int = Field(
        gt=0,
        description="Monto total de la orden en pesos chilenos (mayor que cero).",
        examples=[450000],
    )


class DecisionAprobacion(BaseModel):
    """Decisión humana para aprobar o rechazar una orden de compra pendiente."""

    aprobar: bool = Field(
        description="True para autorizar la emisión de la orden; False para rechazarla.",
        examples=[False],
    )


class EstadoAprobacion(BaseModel):
    """Estado de supervisión humana de una orden de compra en LangGraph."""

    orden_id: str = Field(description="Identificador de la orden de compra.")
    estado: str = Field(
        description="Estado actual: pendiente_aprobacion, aprobada o rechazada."
    )
    emitida: bool = Field(
        description="Indica si la orden fue efectivamente emitida tras aprobación."
    )
    huella_propuesta: str = Field(
        description="Huella SHA-256 corta de la propuesta auditada en el grafo."
    )


class EstadoPedido(BaseModel):
    """Estado de seguimiento de un pedido B2B simulado."""

    pedido_id: str = Field(description="Identificador del pedido con formato PED-0000.")
    estado: str = Field(description="Estado logístico del pedido según datos simulados.")


class CampoInvalido(BaseModel):
    """Detalle puntual de un campo que incumple reglas de validación."""

    campo: str = Field(description="Nombre del campo o zona que incumple la regla.")
    problema: str = Field(description="Motivo de rechazo reportado por la validación.")


class ErrorRespuesta(BaseModel):
    """Formato uniforme de error devuelto por todos los endpoints del servicio."""

    codigo: str = Field(description="Código estable de error para consumo programático.")
    mensaje: str = Field(description="Explicación legible del error sin exponer secretos.")
    campos: list[CampoInvalido] | None = Field(
        default=None,
        description="Lista de campos inválidos cuando el error es 422.",
    )
