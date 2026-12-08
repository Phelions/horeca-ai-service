"""Matriz de Pruebas de HORECA AI Service: seis escenarios (Bloque 42).

Cubre los requisitos imprescindibles de docs/ficha_diseno_funcional.md
(RF-01, RF-02, RF-03, RF-04) y RF-05 con casos validos, invalidos y de borde.
"""

MATRIZ = [
    {
        "id": "MP-01",
        "tipo": "valido",
        "escenario": "mayusculas y espacios sobrantes en consulta",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consulta",
            "json": {"pregunta": "  REINTENTOS ANTE TIMEOUTERROR  "},
        },
        "esperado": {
            "estado": 200,
            "contiene": ["3 veces"],
            "fuentes": ["cliente.py"],
        },
        "cubre": ["RF-01", "RF-02", "RF-03", "CA-01"],
    },
    {
        "id": "MP-02",
        "tipo": "valido",
        "escenario": "solicitud de aprobacion humana queda pendiente",
        "peticion": {
            "metodo": "POST",
            "ruta": "/aprobaciones",
            "json": {
                "orden_id": "OC-3001",
                "proveedor": "Lácteos del Sur Mayorista",
                "monto_clp": 320000,
            },
        },
        "esperado": {
            "estado": 200,
            "contiene": ["pendiente_aprobacion"],
        },
        "cubre": ["RF-04", "CA-06"],
    },
    {
        "id": "MP-03",
        "tipo": "invalido",
        "escenario": "cuerpo sin el campo obligatorio pregunta",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consulta",
            "json": {},
        },
        "esperado": {"estado": 422, "contiene": ["pregunta"]},
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-04",
        "tipo": "invalido",
        "escenario": "pregunta hecha solo de espacios",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consulta",
            "json": {"pregunta": "     "},
        },
        "esperado": {"estado": 422, "contiene": ["entrada_invalida"]},
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-05",
        "tipo": "borde",
        "escenario": "501 caracteres, uno sobre el limite maximo",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consulta",
            "json": {"pregunta": "a" * 501},
        },
        "esperado": {"estado": 422, "contiene": ["500"]},
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-06",
        "tipo": "borde",
        "escenario": "pedido bien escrito que no existe",
        "peticion": {"metodo": "GET", "ruta": "/pedidos/PED-9999"},
        "esperado": {"estado": 404, "contiene": ["no_encontrado"]},
        "cubre": ["RF-05"],
    },
]
