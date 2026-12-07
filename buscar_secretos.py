"""Verifica que no existan secretos en archivos del repo, Git, .env.example ni en imágenes Docker."""

import re
import subprocess
import sys
from pathlib import Path

CLAVE_GOOGLE = re.compile(r"AIza[0-9A-Za-z_\-]{35}")
NOMBRE_SECRETO = re.compile(r"\b[A-Z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD)[A-Z0-9_]*\b")
ASIGNACION = re.compile(
    r"\b[A-Z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD)[A-Z0-9_]*\s*=\s*([^\s#]+)"
)
ASIGNACION_PY = re.compile(
    r"\b[A-Z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD)[A-Z0-9_]*\s*=\s*[\"']([^\"']+)[\"']"
)

CARPETAS_IGNORADAS = {
    ".git",
    ".venv",
    ".venv-viejo",
    "__pycache__",
    ".pytest_cache",
    "vectorstore",
    "vectorstore_gate2",
    "vectorstore_ejemplo",
    "htmlcov",
}
EXTENSIONES_IGNORADAS = {".png", ".jpg", ".jpeg", ".sqlite3", ".pyc", ".pyo", ".bin"}


def ocultar(valor: str) -> str:
    return valor[:3] + "***" if len(valor) > 3 else "***"


def archivos():
    for ruta in Path(".").rglob("*"):
        if not ruta.is_file():
            continue
        if ruta.name == ".env":
            continue
        if any(part in CARPETAS_IGNORADAS for part in ruta.parts):
            continue
        if ruta.suffix.lower() in EXTENSIONES_IGNORADAS:
            continue
        yield ruta


def buscar_en_archivos():
    hallazgos = []
    for ruta in archivos():
        texto = ruta.read_text(encoding="utf-8", errors="ignore")
        for n, linea in enumerate(texto.splitlines(), start=1):
            for m in CLAVE_GOOGLE.finditer(linea):
                hallazgos.append(f"{ruta}:{n} {ocultar(m.group())}")
            regla = ASIGNACION_PY if ruta.suffix == ".py" else ASIGNACION
            for m in regla.finditer(linea):
                valor_bruto = m.group(1)
                if valor_bruto.startswith("${") or valor_bruto in ("None", "True", "False"):
                    continue
                if ruta.name in ("buscar_secretos.py",):
                    continue
                hallazgos.append(f"{ruta}:{n} valor {ocultar(valor_bruto)}")
    return hallazgos


def git(*args):
    r = subprocess.run(["git", *args], capture_output=True, text=True)
    return r.returncode, r.stdout.strip()


def docker_salida(*args):
    r = subprocess.run(["docker", *args], capture_output=True, text=True)
    return r.returncode, r.stdout.strip()


def archivos_limpios():
    hallazgos = buscar_en_archivos()
    if hallazgos:
        return False, f"{len(hallazgos)} hallazgos: {hallazgos[:3]}"
    return True, "ningun valor con forma de secreto"


def env_ignorado():
    codigo, _ = git("check-ignore", "-q", ".env")
    return codigo == 0, ".env figura en .gitignore"


def env_no_versionado():
    _, listado = git("ls-files", ".env")
    return listado == "", "git no sigue el archivo .env"


def ejemplo_sin_valores():
    ruta = Path(".env.example")
    if not ruta.exists():
        return False, "no existe .env.example"
    con_valor = []
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        limpia = linea.strip()
        if not limpia or limpia.startswith("#"):
            continue
        nombre, _, valor = limpia.partition("=")
        if NOMBRE_SECRETO.search(nombre) and valor.strip():
            con_valor.append(nombre)
    if con_valor:
        return False, f"secretos con valor: {con_valor}"
    return True, ".env.example existe y no trae secretos"


def imagen_limpia(imagen=None):
    if imagen is None and len(sys.argv) >= 2:
        imagen = sys.argv[1]
    if not imagen:
        return True, "sin imagen indicada: no se reviso"
    cod_ins, entorno = docker_salida(
        "image",
        "inspect",
        "-f",
        "{{range .Config.Env}}{{println .}}{{end}}",
        imagen,
    )
    if cod_ins != 0:
        return False, f"no se pudo inspeccionar la imagen {imagen}"
    _, historial = docker_salida(
        "history", "--no-trunc", "--format", "{{.CreatedBy}}", imagen
    )
    sospechosos = []
    for linea in (entorno + "\n" + historial).splitlines():
        for m in ASIGNACION.finditer(linea):
            val = m.group(1)
            if val:
                sospechosos.append(ocultar(val))
    if sospechosos:
        return False, f"{imagen} guarda {len(sospechosos)} valores"
    return True, f"{imagen} no guarda valores de secretos"


COMPROBACIONES = [
    ("SEC-1", "archivos sin secretos", archivos_limpios),
    ("SEC-2", ".env ignorado por git", env_ignorado),
    ("SEC-3", ".env fuera del repositorio", env_no_versionado),
    ("SEC-4", ".env.example sin secretos", ejemplo_sin_valores),
    ("SEC-5", "imagen sin secretos", imagen_limpia),
]


def ejecutar():
    cumplidas = 0
    for id_, descripcion, prueba in COMPROBACIONES:
        ok, evidencia = prueba()
        estado = "PASA " if ok else "FALLA"
        print(f"{estado} {id_} {descripcion} -> {evidencia}")
        cumplidas += 1 if ok else 0
    total = len(COMPROBACIONES)
    print(f"\n{cumplidas} de {total} comprobaciones cumplidas")
    return cumplidas == total


if __name__ == "__main__":
    sys.exit(0 if ejecutar() else 1)
