"""Genera cliente.html y proveedor.html (autocontenidos) desde _fuentes/.

Inserta base.css y el simulador de app.js (bloque Sim) en cada plantilla.
Uso:  python _fuentes/build.py
"""
import pathlib

AQUI = pathlib.Path(__file__).resolve().parent
FRONT = AQUI.parent
app = (FRONT / "app.js").read_text(encoding="utf-8")
ini = app.index("function sinTildes")
fin_sha = app.index("const huella")
fin_sha = app.index("\n", fin_sha) + 1
sim_ini = app.index("const Sim = (() => {")
sim_fin = app.index("})();", sim_ini) + len("})();")
SIM = app[ini:fin_sha] + "\n" + app[sim_ini:sim_fin]
CSS = (AQUI / "base.css").read_text(encoding="utf-8")
COMUN = (AQUI / "comun.js").read_text(encoding="utf-8")
# Enlaces entre vistas cuando la pagina corre como artefacto en claude.ai
ARTEFACTOS = {
    "__ART_CLIENTE__": "https://claude.ai/artifact/9Yx1bZdpbrw2sfC1Ftpf1a",
    "__ART_PROVEEDOR__": "https://claude.ai/artifact/Q2tHoyMxQBGy63KJnSsKLJ",
}

for nombre in ("cliente", "proveedor"):
    src = (AQUI / f"{nombre}.html").read_text(encoding="utf-8")
    out = src.replace("/*__CSS__*/", CSS).replace("/*__COMUN__*/", COMUN).replace("/*__SIM__*/", SIM)
    for clave, url in ARTEFACTOS.items():
        out = out.replace(clave, url)
    (FRONT / f"{nombre}.html").write_text(out, encoding="utf-8")
    print("ok", nombre)
