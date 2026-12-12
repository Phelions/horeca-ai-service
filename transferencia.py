"""Registro de la prueba de transferencia de HORECA AI Service (Bloque 45)."""

LECTOR = "Par revisor del curso (Windows 11 / WSL)"
META = {"minutos": 30, "preguntas": 0}
CAUSAS = ("documentacion", "entorno", "expectativa", "producto")
ESTADOS = ("resuelta", "declarada")

PASADAS = [
    {
        "numero": 1,
        "minutos": 34,
        "preguntas_al_autor": 2,
        "llego_a_respuesta": True,
    },
    {
        "numero": 2,
        "minutos": 19,
        "preguntas_al_autor": 0,
        "llego_a_respuesta": True,
    },
]

OBSERVACIONES = [
    {
        "id": "T-01",
        "pasada": 1,
        "momento": "usar la API",
        "que_paso": "Probo /pedidos/PED-1003 y recibio 404 porque no sabia que pedidos simulados existen.",
        "pregunto": True,
        "causa": "documentacion",
        "arreglo": "Tabla de pedidos existentes en docs/api.md y mencion explicita en README.md.",
        "verificacion": ("docs/api.md", "Pedidos que existen"),
        "estado": "resuelta",
    },
    {
        "id": "T-02",
        "pasada": 1,
        "momento": "usar la API",
        "que_paso": "No distinguia que significa cada campo devuelto por GET /salud.",
        "pregunto": False,
        "causa": "documentacion",
        "arreglo": "Tabla con el significado de cada campo de /salud en docs/api.md.",
        "verificacion": ("docs/api.md", "Campos de la respuesta"),
        "estado": "resuelta",
    },
    {
        "id": "T-03",
        "pasada": 1,
        "momento": "usar la API",
        "que_paso": "En Windows PowerShell, curl no interpreto el cuerpo JSON con comillas simples.",
        "pregunto": False,
        "causa": "entorno",
        "arreglo": "Ejemplo equivalente en Python junto a cada curl en docs/api.md.",
        "verificacion": ("docs/api.md", "En Windows PowerShell"),
        "estado": "resuelta",
    },
    {
        "id": "T-04",
        "pasada": 1,
        "momento": "probar un error",
        "que_paso": "Arranco con HORECA_USAR_API_REAL=true sin clave, recibio 503 y no aparecia en docs/api.md.",
        "pregunto": True,
        "causa": "documentacion",
        "arreglo": "El 503 se declara en /salud y /consulta con los ejemplos E-08 y E-09.",
        "verificacion": ("docs/api.md", "E-08"),
        "estado": "resuelta",
    },
    {
        "id": "T-05",
        "pasada": 1,
        "momento": "hacer preguntas",
        "que_paso": "Pregunto \"return policy\" en ingles y el servicio no encontro respuesta.",
        "pregunto": False,
        "causa": "producto",
        "arreglo": "Se declara como limitacion: el modo simulado solo reconoce palabras clave en espanol.",
        "ref": "LIM-02",
        "estado": "declarada",
    },
    {
        "id": "T-06",
        "pasada": 1,
        "momento": "hacer preguntas",
        "que_paso": "Pregunto \"Cuanto tarda mi pedido?\" y no hubo respuesta porque \"pedido\" no es palabra clave.",
        "pregunto": False,
        "causa": "producto",
        "arreglo": "Se declara como limitacion: la recuperacion simulada no entiende sinonimos.",
        "ref": "LIM-02",
        "estado": "declarada",
    },
]
