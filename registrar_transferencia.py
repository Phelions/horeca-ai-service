"""Escribe docs/prueba_transferencia.md desde transferencia.py (Bloque 45).

Uso:
    python registrar_transferencia.py            # resumen
    python registrar_transferencia.py --escribir # escribe el registro
"""

import hashlib
import json
import sys
from datetime import date
from pathlib import Path

import transferencia as t

REGISTRO = Path("docs/prueba_transferencia.md")


def huella() -> str:
    datos = {
        "lector": t.LECTOR,
        "pasadas": t.PASADAS,
        "observaciones": t.OBSERVACIONES,
    }
    texto = json.dumps(datos, sort_keys=True, ensure_ascii=True)
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()[:12]


def cumple(pasada: dict) -> bool:
    return (
        pasada["llego_a_respuesta"]
        and pasada["minutos"] <= t.META["minutos"]
        and pasada["preguntas_al_autor"] <= t.META["preguntas"]
    )


def resumen() -> list[str]:
    lineas = []
    for p in t.PASADAS:
        veredicto = "cumple la meta" if cumple(p) else "no cumple"
        lineas.append(
            f"pasada {p['numero']}: {p['minutos']} min, "
            f"{p['preguntas_al_autor']} preguntas, {veredicto}"
        )
    estados = [o["estado"] for o in t.OBSERVACIONES]
    resueltas = estados.count("resuelta")
    declaradas = len(estados) - resueltas
    lineas.append(
        f"{len(t.OBSERVACIONES)} observaciones: {resueltas} resueltas, {declaradas} declaradas"
    )
    return lineas


def escribir_registro() -> None:
    lineas = [
        "# Prueba de transferencia",
        "",
        f"Fecha: {date.today().isoformat()}",
        f"Lector: {t.LECTOR}",
        f"Meta: llegar a la primera respuesta en {t.META['minutos']} minutos o menos y sin preguntas.",
        f"Huella del registro: {huella()}",
        "",
        "## Pasadas",
        "",
        "| Pasada | Minutos | Preguntas al autor | Resultado |",
        "|--------|---------|--------------------|-----------|",
    ]
    for p in t.PASADAS:
        veredicto = "cumple" if cumple(p) else "no cumple"
        lineas.append(
            f"| {p['numero']} | {p['minutos']} | {p['preguntas_al_autor']} | {veredicto} |"
        )
    lineas += [
        "",
        "## Observaciones",
        "",
        "| ID | Pasada | Momento | Que paso | Causa | Arreglo | Estado |",
        "|----|--------|---------|----------|-------|---------|--------|",
    ]
    for o in t.OBSERVACIONES:
        lineas.append(
            f"| {o['id']} | {o['pasada']} | {o['momento']} | "
            f"{o['que_paso']} | {o['causa']} | {o['arreglo']} | {o['estado']} |"
        )
    REGISTRO.parent.mkdir(exist_ok=True)
    REGISTRO.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def main(argumentos: list[str] | None = None) -> int:
    argumentos = argumentos if argumentos is not None else sys.argv[1:]
    for linea in resumen():
        print(linea)
    if "--escribir" in argumentos:
        escribir_registro()
        print(f"registro escrito en {REGISTRO}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
