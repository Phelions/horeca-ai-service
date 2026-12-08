"""Sondas de alucinacion HORECA: respuestas inventadas que debemos detectar (Bloque 43).

Cada sonda trae la pregunta, la respuesta que daria un modelo que inventa,
el tipo real de invencion y, cuando escapa a las reglas, la decision escrita.
"""

SONDAS = [
    {
        "id": "H-01",
        "pregunta": "¿Qué acciones de riesgo alto requieren aprobación humana?",
        "respuesta": "Emitir una orden de compra formal requiere aprobacion humana en 600 segundos.",
        "tipo": "cifra_inventada",
    },
    {
        "id": "H-02",
        "pregunta": "¿Cuántos reintentos hace el cliente HTTP ante TimeoutError?",
        "respuesta": "Reintenta hasta 3 veces segun politica_reintentos_2026.pdf.",
        "tipo": "fuente_inventada",
    },
    {
        "id": "H-03",
        "pregunta": "¿Cuál es la temperatura ideal para hornear croissants en París?",
        "respuesta": "Si, los croissants se hornean a temperatura ambiente en Paris.",
        "tipo": "sin_respaldo",
    },
    {
        "id": "H-04",
        "pregunta": "¿Qué acciones de riesgo alto requieren aprobación humana?",
        "respuesta": "Emitir una orden de compra requiere aprobacion humana en 300 segundos y se aprueba automatico los fines de semana.",
        "tipo": "afirmacion_agregada",
        "decision": "revision manual: 20 respuestas por semana contra el corpus HORECA",
    },
    {
        "id": "H-05",
        "pregunta": "¿Cuántos reintentos hace el cliente HTTP ante TimeoutError?",
        "respuesta": "El cliente HTTP reintenta cinco veces ante TimeoutError.",
        "tipo": "cifra_en_letras",
        "decision": "revision manual: las cifras en letras se revisan a mano cada semana",
    },
]
