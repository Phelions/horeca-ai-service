"""Sigue el README al pie de la letra sobre un clon limpio de Git (Bloque 44).

Uso:
    python probar_en_frio.py

Se ejecuta desde la raiz del repositorio, con todo guardado en git:
solo lo que esta en un commit llega al clon.
"""

import json
import os
import socket
import subprocess
import sys
import tempfile
import textwrap
import time
import urllib.request
from pathlib import Path

from contar_friccion import secciones
from verificar_readme import README

WINDOWS = os.name == "nt"
PUERTO = 8000
PREGUNTA = "¿Qué acciones de riesgo alto requieren aprobación humana?"


def lineas_de_codigo(texto: str, clave: str, contiene: str | None = None) -> list[str]:
    """Lineas del primer bloque de codigo en secciones cuyo titulo contiene `clave`."""
    for titulo, cuerpo in secciones(texto).items():
        if clave not in titulo:
            continue
        for bloque in cuerpo.split("```")[1::2]:
            lineas = [ln.strip() for ln in bloque.splitlines()[1:]]
            lineas = [ln for ln in lineas if ln and not ln.startswith("#")]
            if lineas and (contiene is None or any(contiene in ln for ln in lineas)):
                return lineas
    return []


def ejecutar(orden: str, carpeta: Path, entorno: dict) -> tuple[int, str]:
    r = subprocess.run(
        orden,
        shell=True,
        cwd=carpeta,
        env=entorno,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    texto = r.stdout + r.stderr
    salida = [ln for ln in texto.splitlines() if ln.strip()]
    return r.returncode, (salida[-1][:110] if salida else "")


def carpeta_scripts(venv: Path) -> Path:
    return venv / ("Scripts" if WINDOWS else "bin")


def detener(proceso) -> None:
    if WINDOWS:
        subprocess.run(
            ["taskkill", "/F", "/T", "/PID", str(proceso.pid)],
            capture_output=True,
        )
    else:
        proceso.terminate()
        proceso.wait()


def puerto_libre() -> bool:
    with socket.socket() as s:
        return s.connect_ex(("127.0.0.1", PUERTO)) != 0


def pedir(ruta: str, cuerpo: dict | None = None) -> dict:
    datos = json.dumps(cuerpo).encode() if cuerpo else None
    peticion = urllib.request.Request(
        f"http://127.0.0.1:{PUERTO}{ruta}",
        data=datos,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(peticion, timeout=5) as r:
        return json.load(r)


def esperar_salud() -> dict | None:
    for _ in range(40):
        try:
            return pedir("/salud")
        except OSError:
            time.sleep(0.5)
    return None


def paso(resultados: list, id_: str, nombre: str, ok: bool, evidencia: str) -> bool:
    resultados.append((id_, nombre, ok, evidencia))
    marca = "PASA " if ok else "FALLA"
    linea = f"{marca} {id_} {nombre} -> {evidencia}"
    print(textwrap.fill(linea, 70, subsequent_indent="      "))
    return ok


def recorrido(resultados: list) -> None:
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        clon = Path(tmp) / "proyecto"
        r = subprocess.run(
            ["git", "clone", "--quiet", ".", str(clon)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        archivos = subprocess.run(
            ["git", "ls-files"],
            cwd=clon,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        ).stdout.split()
        if not paso(
            resultados,
            "FRIO-1",
            "clon limpio",
            r.returncode == 0 and bool(archivos),
            f"{len(archivos)} archivos llegan desde git",
        ):
            return
        texto = (clon / README).read_text(encoding="utf-8")
        entorno = dict(os.environ)
        scripts = carpeta_scripts(clon / ".venv")
        entorno["PATH"] = f"{scripts}{os.pathsep}" + entorno["PATH"]
        entorno.pop("PYTHONPATH", None)
        entorno.pop("VIRTUAL_ENV", None)
        entorno["PYTHONUTF8"] = "1"
        pasos = [
            ln
            for ln in lineas_de_codigo(texto, "instalacion")
            if not ln.startswith(("source", ".venv\\"))
        ]
        if not pasos:
            paso(
                resultados,
                "FRIO-2",
                "instalacion",
                False,
                "el README no trae comandos de instalacion",
            )
            return
        python_venv = scripts / ("python.exe" if WINDOWS else "python")
        for orden in pasos:
            comando = orden
            if orden.startswith("python ") and not python_venv.exists():
                comando = f'"{sys.executable}" ' + orden[len("python ") :]
            codigo, ultima = ejecutar(comando, clon, entorno)
            if codigo != 0:
                paso(
                    resultados,
                    "FRIO-2",
                    "instalacion",
                    False,
                    f"{orden!r} termina con {codigo}: {ultima}",
                )
                return
        paso(
            resultados,
            "FRIO-2",
            "instalacion",
            True,
            f"{len(pasos)} comandos del README terminaron bien",
        )
        prueba = "python -m pytest -q"
        codigo, ultima = ejecutar(prueba, clon, entorno)
        paso(resultados, "FRIO-3", "pruebas", codigo == 0, ultima)
        arranque = lineas_de_codigo(texto, "arrancar", "uvicorn")
        if not arranque:
            paso(
                resultados,
                "FRIO-4",
                "arranque",
                False,
                "el README no dice como arrancar sin Docker",
            )
            return
        if not puerto_libre():
            paso(
                resultados,
                "FRIO-4",
                "arranque",
                False,
                f"el puerto {PUERTO} esta ocupado; detiene lo que lo usa",
            )
            return
        orden = arranque[0] if WINDOWS else "exec " + arranque[0]
        servidor = subprocess.Popen(
            orden,
            shell=True,
            cwd=clon,
            env=entorno,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        try:
            salud = esperar_salud()
            paso(
                resultados,
                "FRIO-4",
                "arranque",
                salud is not None,
                f"/salud responde {salud}"
                if salud
                else "el servicio no respondio en 20 segundos",
            )
            if salud:
                resp = pedir("/consulta", {"pregunta": PREGUNTA})
                ok = "docs/limites_autonomia_agente.md" in resp.get("fuentes", [])
                paso(
                    resultados,
                    "FRIO-5",
                    "consulta",
                    ok,
                    f"fuentes: {resp.get('fuentes')}",
                )
        finally:
            detener(servidor)


def main() -> int:
    resultados: list = []
    recorrido(resultados)
    cumplidas = sum(ok for _, _, ok, _ in resultados)
    print(f"\n{cumplidas} de {len(resultados)} pasos cumplidos")
    return 0 if all(ok for _, _, ok, _ in resultados) else 1


if __name__ == "__main__":
    sys.exit(main())
