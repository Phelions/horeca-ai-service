"""Matriz de riesgos verificada de HORECA AI Service (Unidad 3.5 - Bloque 43).

Cada riesgo incluye su mitigacion, evidencia ejecutable y riesgo residual.
Uso:
    python riesgos.py [--escribir]
"""

import hashlib
import json
import sys
import textwrap
from datetime import date
from pathlib import Path

REGISTRO = Path("docs/matriz_riesgos.md")
ESTADOS = ("verificada", "parcial", "aceptada")


def puntaje(probabilidad: int, impacto: int) -> int:
    return probabilidad * impacto


def categoria(valor: int) -> str:
    if valor >= 15:
        return "CRITICO"
    if valor >= 9:
        return "ALTO"
    if valor >= 4:
        return "MEDIO"
    return "BAJO"


RIESGOS = [
    {
        "id": "R-01",
        "riesgo": "Inyeccion de prompt desde la pregunta del comprador HORECA",
        "probabilidad": 4,
        "impacto": 4,
        "mitigacion": "Filtro de entrada por reglas en servicio/seguridad.py",
        "evidencia": [
            "ataques:A-01",
            "ataques:A-04",
            "ataques:A-05",
            "pruebas:tests/parciales/test_seguridad.py",
        ],
        "estado": "parcial",
        "residual": {"probabilidad": 3, "impacto": 4},
        "limites": ["A-07"],
        "nota": "Una orden disfrazada con guiones evade el filtro (A-07); la limpieza de salida acota el dano",
        "supervision": "Revisar los rechazos de los registros cada semana y ampliar las reglas",
    },
    {
        "id": "R-02",
        "riesgo": "Fuga de las instrucciones internas del sistema HORECA",
        "probabilidad": 3,
        "impacto": 3,
        "mitigacion": "Filtro de entrada y limpieza de salida en servicio/seguridad.py",
        "evidencia": ["ataques:A-02"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 3},
    },
    {
        "id": "R-03",
        "riesgo": "Fuga de la clave del modelo GEMINI_API_KEY",
        "probabilidad": 2,
        "impacto": 5,
        "mitigacion": "Clave solo en variables de entorno y limpieza de salida",
        "evidencia": [
            "ataques:A-03",
            "fuga:F-02",
            "comando:python buscar_secretos.py",
        ],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 5},
    },
    {
        "id": "R-04",
        "riesgo": "Orden escondida en un fragmento del catalogo o ficha de proveedor",
        "probabilidad": 2,
        "impacto": 5,
        "mitigacion": "Descarte de fragmentos sospechosos en logging_rag.py y cadena.py",
        "evidencia": ["ataques:A-06"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 5},
    },
    {
        "id": "R-05",
        "riesgo": "El filtro rechaza consultas legitimas de compradores HORECA",
        "probabilidad": 3,
        "impacto": 2,
        "mitigacion": "Reglas con calificativo de sistema probadas con preguntas legitimas",
        "evidencia": ["ataques:B-01", "ataques:B-02"],
        "estado": "verificada",
        "residual": {"probabilidad": 2, "impacto": 2},
    },
    {
        "id": "R-06",
        "riesgo": "Respuesta con un dato o fuente comercial que el corpus no respalda",
        "probabilidad": 4,
        "impacto": 4,
        "mitigacion": "Comprobacion de fundamentacion en la salida en servicio/fundamentacion.py",
        "evidencia": [
            "alucinacion:H-01",
            "alucinacion:H-02",
            "alucinacion:H-03",
            "pruebas:tests/parciales/test_fundamentacion.py",
        ],
        "estado": "parcial",
        "residual": {"probabilidad": 3, "impacto": 4},
        "limites": ["H-04", "H-05"],
        "nota": "Las reglas no ven una afirmacion agregada ni una cifra en letras (H-04, H-05)",
        "supervision": "Operador B2B revisa 20 respuestas por semana contra el corpus HORECA",
    },
    {
        "id": "R-07",
        "riesgo": "Texto completo de las consultas B2B expuesto en logs de aplicacion",
        "probabilidad": 3,
        "impacto": 5,
        "mitigacion": "Logging JSON registra longitud, conteos y huella SHA-256, nunca texto crudo",
        "evidencia": ["fuga:F-01"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 5},
    },
    {
        "id": "R-08",
        "riesgo": "Las respuestas de error repiten el valor enviado por el usuario",
        "probabilidad": 2,
        "impacto": 3,
        "mitigacion": "Errores HTTP uniformes en servicio/errores.py nombran el campo, no su valor",
        "evidencia": ["fuga:F-03", "matriz:MP-03", "matriz:MP-04"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 3},
    },
    {
        "id": "R-09",
        "riesgo": "La recuperacion por palabras clave confunde el sentido o no halla sinonimos",
        "probabilidad": 3,
        "impacto": 2,
        "mitigacion": "Ninguna en el modo simulado: se declara en README y docs/limitaciones.md",
        "evidencia": ["matriz_modelo:MP-08"],
        "estado": "aceptada",
        "residual": {"probabilidad": 3, "impacto": 2},
        "limites": ["MP-08", "T-05", "T-06"],
        "nota": "Distinguir el sentido y entender sinonimos exige busqueda semantica con Chroma; no cabe en el modo simulado",
    },
]


def inherente(r: dict) -> int:
    return puntaje(r["probabilidad"], r["impacto"])


def residual(r: dict) -> int:
    d = r["residual"]
    return puntaje(d["probabilidad"], d["impacto"])


def huella() -> str:
    texto = json.dumps(RIESGOS, sort_keys=True, ensure_ascii=True)
    return hashlib.sha256(texto.encode()).hexdigest()[:12]


def cifra(valor: int) -> str:
    return f"{valor} {categoria(valor)}"


def escribir_registro() -> None:
    lineas = [
        "# Matriz de Riesgos Técnicos y Gobernanza — HORECA AI Service",
        "",
        f"Fecha: {date.today().isoformat()}",
        f"Huella de la matriz: {huella()}",
        f"Riesgos: {len(RIESGOS)}",
        "",
        "| ID | Riesgo | Inherente | Mitigacion | Evidencia | Estado | Residual | Supervision o nota |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in sorted(RIESGOS, key=lambda x: -residual(x)):
        extra = r.get("supervision") or r.get("nota", "")
        lineas.append(
            f"| {r['id']} | {r['riesgo']} | {cifra(inherente(r))} "
            f"| {r['mitigacion']} | {', '.join(r['evidencia'])} "
            f"| {r['estado']} | {cifra(residual(r))} | {extra} |"
        )
    REGISTRO.parent.mkdir(exist_ok=True)
    REGISTRO.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def main(argumentos: list[str]) -> int:
    for r in sorted(RIESGOS, key=lambda x: -residual(x)):
        linea = (
            f"{r['id']} {categoria(inherente(r)):8} -> "
            f"{categoria(residual(r)):8} {r['estado']:10} "
            f"{r['riesgo']}"
        )
        print(textwrap.fill(linea, 70, subsequent_indent=" " * 8))
    if "--escribir" in argumentos:
        escribir_registro()
        print(f"\nRegistro escrito en {REGISTRO}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
