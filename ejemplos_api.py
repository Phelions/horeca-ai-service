"""Ejemplos ejecutables que ilustran la API HORECA para generar docs/api.md (Bloque 45).

Cada ejemplo guarda solo la peticion: la respuesta se obtiene al ejecutar
el servicio en memoria con generar_api_md.py.
"""

EJEMPLOS = [
    {
        "id": "E-01",
        "titulo": "El servicio esta listo",
        "metodo": "GET",
        "ruta": "/salud",
    },
    {
        "id": "E-02",
        "titulo": "Una pregunta que el corpus HORECA responde",
        "metodo": "POST",
        "ruta": "/consulta",
        "json": {"pregunta": "¿Qué acciones de riesgo alto requieren aprobación humana?"},
    },
    {
        "id": "E-03",
        "titulo": "Una pregunta fuera del corpus HORECA",
        "metodo": "POST",
        "ruta": "/consulta",
        "json": {"pregunta": "¿Cuál es la temperatura ideal para hornear croissants en París?"},
    },
    {
        "id": "E-04",
        "titulo": "Falta el campo obligatorio pregunta",
        "metodo": "POST",
        "ruta": "/consulta",
        "json": {"question": "riesgo alto"},
    },
    {
        "id": "E-05",
        "titulo": "Un pedido simulado que existe",
        "metodo": "GET",
        "ruta": "/pedidos/PED-1001",
    },
    {
        "id": "E-06",
        "titulo": "Un pedido simulado que no existe",
        "metodo": "GET",
        "ruta": "/pedidos/PED-9999",
    },
    {
        "id": "E-07",
        "titulo": "Un identificador de pedido mal formado",
        "metodo": "GET",
        "ruta": "/pedidos/1001",
    },
    {
        "id": "E-08",
        "titulo": "El servicio pide el modelo real sin clave configurada",
        "metodo": "GET",
        "ruta": "/salud",
        "entorno": {"HORECA_USAR_API_REAL": "true", "GEMINI_API_KEY": None},
    },
    {
        "id": "E-09",
        "titulo": "Una consulta cuando el modelo real no esta disponible",
        "metodo": "POST",
        "ruta": "/consulta",
        "json": {"pregunta": "¿Qué acciones de riesgo alto requieren aprobación humana?"},
        "entorno": {"HORECA_USAR_API_REAL": "true", "GEMINI_API_KEY": None},
    },
    {
        "id": "E-10",
        "titulo": "Solicitar aprobacion humana para una orden de compra",
        "metodo": "POST",
        "ruta": "/aprobaciones",
        "json": {
            "orden_id": "OC-4001",
            "proveedor": "Lácteos del Sur Mayorista",
            "monto_clp": 350000,
        },
    },
    {
        "id": "E-11",
        "titulo": "Resolver una orden de compra inexistente",
        "metodo": "POST",
        "ruta": "/aprobaciones/OC-9999",
        "json": {"aprobar": False},
    },
]

SALUD_CAMPOS = {
    "estado": "ok si el servicio puede responder; error si falta la clave con HORECA_USAR_API_REAL=true.",
    "entorno": "Valor de ENTORNO: desarrollo o produccion.",
    "modelo": "configurado si hay GEMINI_API_KEY en el entorno; sin clave si no.",
    "motivo": "Solo con estado error: razon por la que el modelo real no esta disponible.",
}
