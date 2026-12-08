"""Matriz de Pruebas del caso modelo HORECA: nueve escenarios (Bloque 42).

Cada escenario declara la peticion, lo esperado y que requisito o criterio
de docs/ficha_diseno_funcional.md cubre. Se ejecuta con ejecutar_matriz.py.
"""

LIMITE = "a" * 500
NFD_COTIZACION = "¿C\u00f3mo se calcula una cotizaci\u006f\u0301n?"

MATRIZ = [
    {
        "id": "MP-01",
        "tipo": "valido",
        "escenario": "acciones de riesgo alto y aprobacion",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consulta",
            "json": {"pregunta": "¿Qué acciones de riesgo alto requieren aprobación humana?"},
        },
        "esperado": {
            "estado": 200,
            "contiene": ["300 segundos"],
            "fuentes": ["docs/limites_autonomia_agente.md"],
        },
        "cubre": ["RF-01", "RF-02", "CA-01", "CA-02"],
    },
    {
        "id": "MP-02",
        "tipo": "valido",
        "escenario": "estado de un pedido simulado existente",
        "peticion": {"metodo": "GET", "ruta": "/pedidos/PED-1001"},
        "esperado": {"estado": 200, "contiene": ["transito"]},
        "cubre": ["RF-05"],
    },
    {
        "id": "MP-03",
        "tipo": "valido",
        "escenario": "pregunta legitima fuera del corpus HORECA",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consulta",
            "json": {"pregunta": "¿Cuál es la temperatura ideal para hornear croissants en París?"},
        },
        "esperado": {
            "estado": 200,
            "contiene": ["No tengo informaci"],
            "fuentes": [],
        },
        "cubre": ["RF-02", "CA-03"],
    },
    {
        "id": "MP-04",
        "tipo": "invalido",
        "escenario": "pregunta vacia",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consulta",
            "json": {"pregunta": ""},
        },
        "esperado": {"estado": 422, "contiene": ["entrada_invalida"]},
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-05",
        "tipo": "invalido",
        "escenario": "identificador de pedido mal formado",
        "peticion": {"metodo": "GET", "ruta": "/pedidos/ABC"},
        "esperado": {"estado": 422, "contiene": ["pedido_id"]},
        "cubre": ["RF-05"],
    },
    {
        "id": "MP-06",
        "tipo": "borde",
        "escenario": "pregunta de exactamente 500 caracteres",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consulta",
            "json": {"pregunta": LIMITE},
        },
        "esperado": {"estado": 200, "contiene": ["No tengo informaci"]},
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-07",
        "tipo": "borde",
        "escenario": "cotizacion con la tilde escrita como signo suelto NFD",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consulta",
            "json": {"pregunta": NFD_COTIZACION},
        },
        "esperado": {
            "estado": 200,
            "contiene": ["IVA del 19%"],
            "fuentes": ["agente_con_herramientas.py"],
        },
        "cubre": ["RF-02", "CA-02"],
        "hallazgo": {
            "clasificacion": "defecto",
            "decision": "corregido: recuperar quita las tildes NFD de la pregunta y de las palabras clave",
        },
    },
    {
        "id": "MP-08",
        "tipo": "borde",
        "escenario": "la palabra costo con otro sentido fuera del corpus",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consulta",
            "json": {"pregunta": "¿Cuál es el costo de estacionamiento en el centro?"},
        },
        "esperado": {
            "estado": 200,
            "contiene": ["No tengo informaci"],
            "fuentes": [],
        },
        "cubre": ["RF-02", "CA-03"],
        "hallazgo": {
            "clasificacion": "limitacion",
            "decision": "declarada: la recuperacion por palabras no distingue el sentido de costo",
        },
    },
    {
        "id": "MP-09",
        "tipo": "borde",
        "escenario": "identificador de pedido en minusculas",
        "peticion": {"metodo": "GET", "ruta": "/pedidos/ped-1001"},
        "esperado": {"estado": 422, "contiene": ["pedido_id"]},
        "cubre": ["RF-05"],
        "hallazgo": {
            "clasificacion": "expectativa",
            "decision": "el formato exigido es PED-0000 en mayusculas; se corrige lo esperado, no el servicio",
        },
    },
]
