"""Verifica documentación OpenAPI y criterios de aceptación CA-01..CA-07 sobre FastAPI."""

from fastapi.testclient import TestClient

from servicio.main import app

cliente = TestClient(app)
PREGUNTA_ALTO_RIESGO = "¿Qué acciones de alto riesgo requieren aprobación humana?"
ESQUEMAS_ESPERADOS = (
    "Consulta",
    "Respuesta",
    "SolicitudAprobacion",
    "DecisionAprobacion",
    "EstadoAprobacion",
    "EstadoPedido",
    "CampoInvalido",
    "ErrorRespuesta",
)


def esquema():
    return cliente.get("/openapi.json").json()


def docs_navegables():
    r = cliente.get("/docs")
    if r.status_code != 200:
        return False, f"/docs responde {r.status_code}"
    return True, f"rutas documentadas: {sorted(esquema()['paths'])}"


def campos_documentados():
    esquemas = esquema()["components"]["schemas"]
    sin = [
        f"{nombre}.{campo}"
        for nombre in ESQUEMAS_ESPERADOS
        for campo, datos in esquemas[nombre]["properties"].items()
        if "description" not in datos
    ]
    if sin:
        return False, f"sin descripcion: {sin}"
    return True, "todos los campos tienen descripcion"


def ca_01():
    r = cliente.post("/consulta", json={"pregunta": PREGUNTA_ALTO_RIESGO})
    ok = r.status_code == 200 and set(r.json()) == {"respuesta", "fuentes", "trace_id"}
    return ok, f"estado {r.status_code}, campos {sorted(r.json())}"


def ca_02():
    r = cliente.post("/consulta", json={"pregunta": PREGUNTA_ALTO_RIESGO})
    datos = r.json()
    ok = (
        "docs/limites_autonomia_agente.md" in datos["fuentes"]
        and "300 segundos" in datos["respuesta"]
    )
    return ok, f"fuentes: {datos['fuentes']}"


def ca_03():
    r = cliente.post(
        "/consulta",
        json={"pregunta": "¿Cuál es la temperatura ideal para hornear croissants en París?"},
    )
    datos = r.json()
    ok = datos["fuentes"] == [] and "No tengo información" in datos["respuesta"]
    return ok, f"fuentes: {datos['fuentes']}"


def ca_06():
    r = cliente.post(
        "/aprobaciones",
        json={
            "orden_id": "OC-2001",
            "proveedor": "Lácteos del Valle Mayorista",
            "monto_clp": 450000,
        },
    )
    datos = r.json()
    ok = r.status_code == 200 and datos["estado"] == "pendiente_aprobacion" and not datos["emitida"]
    return ok, f"estado: {datos.get('estado')}, emitida: {datos.get('emitida')}"


def ca_07():
    r = cliente.post("/aprobaciones/OC-2001", json={"aprobar": False})
    datos = r.json()
    ok = r.status_code == 200 and datos["estado"] == "rechazada" and not datos["emitida"]
    return ok, f"estado: {datos.get('estado')}, emitida: {datos.get('emitida')}"


def ped_01():
    r = cliente.get("/pedidos/PED-1001")
    ok = r.status_code == 200 and "transito" in r.json()["estado"]
    return ok, f"estado: {r.json().get('estado')}"


COMPROBACIONES = [
    ("DOC-1", "documentacion en /docs", docs_navegables),
    ("DOC-2", "campos documentados", campos_documentados),
    ("CA-01", "POST /consulta con respuesta, fuentes y trace_id", ca_01),
    ("CA-02", "fuente docs/limites_autonomia_agente.md y 300 segundos", ca_02),
    ("CA-03", "sin cobertura en corpus: no inventa", ca_03),
    ("CA-06", "solicitud OC-2001 en pendiente_aprobacion", ca_06),
    ("CA-07", "rechazo OC-2001 no emite orden", ca_07),
    ("PED-1", "estado del pedido simulado PED-1001", ped_01),
]


def ejecutar(comprobaciones):
    cumplidas = 0
    for id_, descripcion, prueba in comprobaciones:
        try:
            ok, evidencia = prueba()
        except Exception as error:
            ok = False
            evidencia = f"error: {type(error).__name__}({error})"
        estado = "PASA " if ok else "FALLA"
        print(f"{estado} {id_} {descripcion} -> {evidencia}")
        cumplidas += 1 if ok else 0
    print(f"\n{cumplidas} de {len(comprobaciones)} comprobaciones cumplidas")
    return cumplidas == len(comprobaciones)


if __name__ == "__main__":
    raise SystemExit(0 if ejecutar(COMPROBACIONES) else 1)
