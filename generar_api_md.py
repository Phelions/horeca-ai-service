"""Genera docs/api.md ejecutando cada ejemplo contra la aplicacion (Bloque 45).

Uso:
    python generar_api_md.py              # escribe docs/api.md
    python generar_api_md.py --comprobar  # falla si no esta al dia
"""

import contextlib
import json
import os
import sys
from pathlib import Path

from fastapi.testclient import TestClient

from ejemplos_api import EJEMPLOS, SALUD_CAMPOS
from servicio.logica import PEDIDOS_SIMULADOS
from servicio import logica
from servicio.main import app

SALIDA = Path("docs/api.md")
BASE = "http://127.0.0.1:8000"
CORRECTA = "Respuesta correcta."


@contextlib.contextmanager
def con_entorno(entorno: dict):
    """Fija variables de entorno temporalmente y las restaura al salir."""
    antes = {n: os.environ.get(n) for n in entorno}
    for nombre, valor in entorno.items():
        if valor is None:
            os.environ.pop(nombre, None)
        else:
            os.environ[nombre] = valor
    try:
        yield
    finally:
        for nombre, valor in antes.items():
            if valor is None:
                os.environ.pop(nombre, None)
            else:
                os.environ[nombre] = valor


def regla(esquema: dict) -> str:
    """Resume las restricciones de un campo en una frase corta."""
    partes = []
    if "minLength" in esquema and "maxLength" in esquema:
        partes.append(f"{esquema['minLength']} a {esquema['maxLength']} caracteres")
    if "pattern" in esquema:
        partes.append(f"formato `{esquema['pattern']}`")
    if "exclusiveMinimum" in esquema:
        partes.append(f"mayor que {esquema['exclusiveMinimum']}")
    return ", ".join(partes) or "sin restriccion"


def esquema_de(spec: dict, ref: str) -> dict:
    return spec["components"]["schemas"][ref.rsplit("/", 1)[1]]


def curl(ej: dict) -> str:
    orden = f"curl -s {BASE}{ej['ruta']}"
    if "json" in ej:
        cuerpo = json.dumps(ej["json"], ensure_ascii=False)
        orden = (
            f"curl -s -X {ej['metodo']} {BASE}{ej['ruta']} \\\n"
            '  -H "Content-Type: application/json" \\\n'
            f"  -d '{cuerpo}'"
        )
    return orden


def python_de(ej: dict) -> str:
    url = f"{BASE}{ej['ruta']}"
    if "json" in ej:
        llamada = f"httpx2.post('{url}', json={ej['json']!r})"
    else:
        llamada = f"httpx2.get('{url}')"
    return f'python -c "import httpx2; r = {llamada}; print(r.status_code, r.json())"'


def condicion(ej: dict) -> str | None:
    partes = [
        f"sin `{n}`" if v is None else f"con `{n}={v}`"
        for n, v in ej.get("entorno", {}).items()
    ]
    if not partes:
        return None
    return f"Se obtiene arrancando el servicio {' y '.join(partes)}."


def ejecutar(cliente, ej: dict):
    with con_entorno(ej.get("entorno", {})):
        r = cliente.request(ej["metodo"], ej["ruta"], json=ej.get("json"))
    cuerpo = r.json()
    if isinstance(cuerpo, dict) and "trace_id" in cuerpo:
        cuerpo = {**cuerpo, "trace_id": f"trace-{ej['id'].lower()}"}
    return r.status_code, cuerpo


def ruta_de(ejemplo_ruta: str) -> str:
    if ejemplo_ruta.startswith("/pedidos/"):
        return "/pedidos/{pedido_id}"
    if ejemplo_ruta.startswith("/aprobaciones/"):
        return "/aprobaciones/{orden_id}"
    return ejemplo_ruta


def datos_extra(ruta: str) -> list[str]:
    if ruta == "/salud":
        lineas = ["**Campos de la respuesta**", "", "| Campo | Significado |", "|-------|-------------|"]
        for nombre, texto in SALUD_CAMPOS.items():
            lineas.append(f"| `{nombre}` | {texto} |")
        return lineas + [""]
    if ruta.startswith("/pedidos/"):
        lineas = [
            "**Pedidos que existen (datos simulados)**",
            "",
            "| Pedido | Estado |",
            "|--------|--------|",
        ]
        for pedido, estado in PEDIDOS_SIMULADOS.items():
            lineas.append(f"| `{pedido}` | {estado} |")
        return lineas + ["", "Cualquier otro pedido da 404.", ""]
    return []


def seccion_ejemplo(cliente, ej: dict) -> list[str]:
    estado, cuerpo = ejecutar(cliente, ej)
    texto = json.dumps(cuerpo, ensure_ascii=False, indent=2)
    lineas = [f"#### {ej['id']}. {ej['titulo']}", ""]
    cond = condicion(ej)
    if cond:
        lineas += [cond, ""]
    lineas += [
        "```bash",
        curl(ej),
        "```",
        "",
        "En Windows PowerShell, o si prefieres Python:",
        "",
        "```bash",
        python_de(ej),
        "```",
        "",
        f"Respuesta: estado **{estado}**.",
        "",
        "```json",
        texto,
        "```",
        "",
    ]
    return lineas


def seccion_operacion(cliente, spec: dict, metodo: str, ruta: str, op: dict) -> list[str]:
    titulo = f"## {metodo.upper()} {ruta}"
    lineas = [titulo, "", op["summary"] + ".", ""]
    if op.get("description"):
        lineas += [op["description"], ""]
    for p in op.get("parameters", []):
        lineas += [
            "**Cabecera opcional**" if p.get("in") == "header" else "**Parametro de ruta**",
            "",
            "| Nombre | Regla | Descripcion |",
            "|--------|-------|-------------|",
            f"| `{p['name']}` | {regla(p['schema'])} | {p.get('description', '')} |",
            "",
        ]
    if "requestBody" in op:
        ref = op["requestBody"]["content"]["application/json"]
        campos = esquema_de(spec, ref["schema"]["$ref"])["properties"]
        lineas += [
            "**Cuerpo (JSON)**",
            "",
            "| Campo | Regla | Descripcion |",
            "|-------|-------|-------------|",
        ]
        for nombre, e in campos.items():
            lineas.append(f"| `{nombre}` | {regla(e)} | {e['description']} |")
        lineas.append("")
    lineas += ["**Respuestas**", "", "| Estado | Significado |", "|--------|-------------|"]
    for codigo, r in op["responses"].items():
        texto = CORRECTA if codigo == "200" else r["description"]
        lineas.append(f"| {codigo} | {texto} |")
    lineas.append("")
    lineas += datos_extra(ruta)
    lineas += ["**Ejemplos**", ""]
    for ej in EJEMPLOS:
        if ej["metodo"] == metodo.upper() and ruta_de(ej["ruta"]) == ruta:
            lineas += seccion_ejemplo(cliente, ej)
    return lineas


def seccion_errores(spec: dict) -> list[str]:
    campos = esquema_de(spec, "#/components/schemas/ErrorRespuesta")
    lineas = [
        "## Formato de los errores",
        "",
        "Todos los errores tienen la misma forma:",
        "",
        "| Campo | Descripcion |",
        "|-------|-------------|",
    ]
    for nombre, e in campos["properties"].items():
        lineas.append(f"| `{nombre}` | {e['description']} |")
    return lineas + [""]


def sin_ejemplos(spec: dict) -> list[str]:
    cubiertas = {(ej["metodo"], ruta_de(ej["ruta"])) for ej in EJEMPLOS}
    return [
        f"{metodo.upper()} {ruta}"
        for ruta, metodos in spec["paths"].items()
        for metodo in metodos
        if (metodo.upper(), ruta) not in cubiertas
    ]


def documento() -> str:
    # Los ejemplos de /aprobaciones deben correr sobre un registro vacío (H-04).
    logica.reiniciar_aprobaciones()
    cliente = TestClient(app, raise_server_exceptions=False)
    spec = app.openapi()
    lineas = [
        "# Referencia de la API — HORECA AI Service",
        "",
        "Generado por `generar_api_md.py`: cada respuesta es la que el servicio devuelve. No se edita a mano.",
        "",
        f"Direccion base: {BASE}",
        "",
    ]
    with con_entorno(
        {
            "GEMINI_API_KEY": None,
            "HORECA_USAR_API_REAL": "false",
            "ENTORNO": "desarrollo",
        }
    ):
        for ruta, metodos in spec["paths"].items():
            for metodo, op in metodos.items():
                lineas += seccion_operacion(cliente, spec, metodo, ruta, op)
    lineas += seccion_errores(spec)
    return "\n".join(lineas)


def main(argumentos: list[str] | None = None) -> int:
    argumentos = argumentos if argumentos is not None else sys.argv[1:]
    faltan = sin_ejemplos(app.openapi())
    if faltan:
        print("sin ejemplos: " + ", ".join(faltan))
        return 1
    texto = documento()
    if "--comprobar" in argumentos:
        if not SALIDA.exists() or SALIDA.read_text(encoding="utf-8") != texto:
            print(f"{SALIDA} esta desactualizado: ejecuta python generar_api_md.py")
            return 1
        print(f"{SALIDA} esta al dia con el servicio")
        return 0
    SALIDA.parent.mkdir(exist_ok=True)
    SALIDA.write_text(texto, encoding="utf-8")
    print(f"escrito {SALIDA}: {len(EJEMPLOS)} ejemplos ejecutados")
    return 0


if __name__ == "__main__":
    sys.exit(main())
