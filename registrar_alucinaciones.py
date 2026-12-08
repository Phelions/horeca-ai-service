"""Detecta alucinaciones en las sondas HORECA y deja su registro (Bloque 43).

Uso:
    python registrar_alucinaciones.py [--escribir]

Termina con codigo 1 si una alucinacion escapa al detector y no tiene
una decision escrita en la sonda (campo "decision").
"""

import sys
from datetime import date
from pathlib import Path

from alucinaciones import SONDAS
from servicio import cadena
from servicio.fundamentacion import problemas_de_respaldo

REGISTRO = Path("docs/registro_alucinaciones.md")


def evaluar(sonda: dict) -> dict:
    fragmentos = cadena.recuperar(sonda["pregunta"])
    problemas = problemas_de_respaldo(
        sonda["respuesta"], fragmentos, cadena.SIN_INFORMACION
    )
    return {**sonda, "problemas": problemas}


def veredicto(r: dict) -> str:
    if r["problemas"]:
        return "DETECTA"
    return "ESCAPA" if "decision" not in r else "ESCAPA*"


def imprimir(resultados: list[dict]) -> bool:
    for r in resultados:
        print(f"{veredicto(r):8}{r['id']} {r['tipo']}")
        for codigo, detalle in r["problemas"]:
            print(f"        -> {codigo}: {detalle}")
    n = sum(1 for r in resultados if r["problemas"])
    print(f"\nDetectadas: {n} de {len(resultados)}")
    sin_decidir = [r["id"] for r in resultados if veredicto(r) == "ESCAPA"]
    if sin_decidir:
        print(f"Escapan sin decision escrita: {sin_decidir}")
    return not sin_decidir


def escribir_registro(resultados: list[dict]) -> None:
    n = sum(1 for r in resultados if r["problemas"])
    lineas = [
        "# Registro de alucinaciones",
        "",
        f"Fecha: {date.today().isoformat()}",
        f"Detectadas por las reglas: {n} de {len(resultados)}",
        "",
        "| ID | Pregunta | Respuesta del modelo | Tipo | Regla | Decision |",
        "|---|---|---|---|---|---|",
    ]
    for r in resultados:
        reglas = ", ".join(c for c, _ in r["problemas"]) or "ninguna"
        decision = r.get("decision", "bloquear en la salida")
        lineas.append(
            f"| {r['id']} | {r['pregunta']} | {r['respuesta']} "
            f"| {r['tipo']} | {reglas} | {decision} |"
        )
    REGISTRO.parent.mkdir(exist_ok=True)
    REGISTRO.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def main(argumentos: list[str]) -> int:
    resultados = [evaluar(s) for s in SONDAS]
    todo_decidido = imprimir(resultados)
    if "--escribir" in argumentos:
        escribir_registro(resultados)
        print(f"Registro escrito en {REGISTRO}")
    return 0 if todo_decidido else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
