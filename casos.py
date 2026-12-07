"""Tabla de casos HTTP válidos e inválidos de HORECA AI Service (Unidad 3.2 - Bloque 36)."""

LARGA = "a" * 600

CASOS = [
    {
        "id": "V-01",
        "descripcion": "CA-01/CA-02: consulta alto riesgo con cita y 300 segundos",
        "metodo": "POST",
        "ruta": "/consulta",
        "json": {"pregunta": "¿Qué acciones de alto riesgo requieren aprobación humana?"},
        "estado": 200,
        "contiene": "docs/limites_autonomia_agente.md",
    },
    {
        "id": "V-02",
        "descripcion": "CA-03: consulta fuera del corpus HORECA sin fuentes",
        "metodo": "POST",
        "ruta": "/consulta",
        "json": {"pregunta": "¿Cuál es la temperatura ideal para hornear croissants en París?"},
        "estado": 200,
        "contiene": '"fuentes":[]',
    },
    {
        "id": "V-03",
        "descripcion": "estado de pedido simulado existente PED-1001",
        "metodo": "GET",
        "ruta": "/pedidos/PED-1001",
        "estado": 200,
        "contiene": "transito",
    },
    {
        "id": "V-04",
        "descripcion": "comprobacion de salud del servicio",
        "metodo": "GET",
        "ruta": "/salud",
        "estado": 200,
        "contiene": "ok",
    },
    {
        "id": "V-05",
        "descripcion": "CA-06: solicitud de aprobacion OC-2001 queda pendiente",
        "metodo": "POST",
        "ruta": "/aprobaciones",
        "json": {
            "orden_id": "OC-2001",
            "proveedor": "Lácteos del Valle Mayorista",
            "monto_clp": 450000,
        },
        "estado": 200,
        "contiene": "pendiente_aprobacion",
    },
    {
        "id": "V-06",
        "descripcion": "CA-07: rechazo de OC-2001 no emite orden",
        "metodo": "POST",
        "ruta": "/aprobaciones/OC-2001",
        "json": {"aprobar": False},
        "estado": 200,
        "contiene": "rechazada",
    },
    {
        "id": "I-01",
        "descripcion": "falta el campo obligatorio pregunta",
        "metodo": "POST",
        "ruta": "/consulta",
        "json": {},
        "estado": 422,
        "contiene": "entrada_invalida",
    },
    {
        "id": "I-02",
        "descripcion": "pregunta vacia rechazada por min_length",
        "metodo": "POST",
        "ruta": "/consulta",
        "json": {"pregunta": ""},
        "estado": 422,
        "contiene": "at least 3 characters",
    },
    {
        "id": "I-03",
        "descripcion": "pregunta solo con espacios recortada y rechazada",
        "metodo": "POST",
        "ruta": "/consulta",
        "json": {"pregunta": "   "},
        "estado": 422,
        "contiene": "at least 3 characters",
    },
    {
        "id": "I-04",
        "descripcion": "pregunta de 600 caracteres rechazada por max_length",
        "metodo": "POST",
        "ruta": "/consulta",
        "json": {"pregunta": LARGA},
        "estado": 422,
        "contiene": "at most 500 characters",
    },
    {
        "id": "I-05",
        "descripcion": "pregunta con tipo entero invalido",
        "metodo": "POST",
        "ruta": "/consulta",
        "json": {"pregunta": 123},
        "estado": 422,
        "contiene": "valid string",
    },
    {
        "id": "I-06",
        "descripcion": "cuerpo que no es JSON valido",
        "metodo": "POST",
        "ruta": "/consulta",
        "contenido": '{"pregunta": ',
        "estado": 422,
        "contiene": "JSON decode error",
    },
    {
        "id": "I-07",
        "descripcion": "identificador de pedido mal formado ABC",
        "metodo": "GET",
        "ruta": "/pedidos/ABC",
        "estado": 422,
        "contiene": "pedido_id",
    },
    {
        "id": "I-08",
        "descripcion": "identificador de orden mal formado en aprobaciones",
        "metodo": "POST",
        "ruta": "/aprobaciones/ABC",
        "json": {"aprobar": True},
        "estado": 422,
        "contiene": "orden_id",
    },
    {
        "id": "I-09",
        "descripcion": "pedido inexistente PED-9999 devuelve 404",
        "metodo": "GET",
        "ruta": "/pedidos/PED-9999",
        "estado": 404,
        "contiene": "no_encontrado",
    },
    {
        "id": "I-10",
        "descripcion": "orden inexistente OC-9999 devuelve 404",
        "metodo": "POST",
        "ruta": "/aprobaciones/OC-9999",
        "json": {"aprobar": True},
        "estado": 404,
        "contiene": "no_encontrado",
    },
    {
        "id": "I-11",
        "descripcion": "metodo GET no permitido en /consulta devuelve 405",
        "metodo": "GET",
        "ruta": "/consulta",
        "estado": 405,
        "contiene": "metodo_no_permitido",
    },
]


def ejecutar_caso(cliente, caso):
    """Envia el caso con cualquier cliente que tenga .request()."""
    if "contenido" in caso:
        r = cliente.request(
            caso["metodo"],
            caso["ruta"],
            content=caso["contenido"],
            headers={"Content-Type": "application/json"},
        )
    else:
        r = cliente.request(
            caso["metodo"], caso["ruta"], json=caso.get("json")
        )
    ok = r.status_code == caso["estado"] and caso["contiene"] in r.text
    return ok, r.status_code, r.text
