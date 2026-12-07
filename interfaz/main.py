"""Interfaz web mínima para ejecutivos HORECA que consulta a la API por red interna Compose."""

import json
import os
import urllib.error
import urllib.request

from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse

API_URL = os.environ.get("API_URL", "http://api:8000")
app = FastAPI(title="Interfaz HORECA AI Service", version="0.1.0")

PAGINA = """<!doctype html>
<html lang="es">
<meta charset="utf-8">
<title>HORECA AI Service — Consultas B2B</title>
<h1>HORECA AI Service — Consultas de Compras B2B</h1>
<p>Consulta políticas mayoristas, cadena de frío y reglas de aprobación humana.</p>
<input id="q" size="55" placeholder="Ej: ¿Qué acciones de alto riesgo requieren aprobación humana?">
<button onclick="preguntar()">Preguntar</button>
<pre id="r"></pre>
<script>
async function preguntar() {
  const q = encodeURIComponent(document.getElementById("q").value);
  const r = await fetch("/preguntar?texto=" + q);
  document.getElementById("r").textContent =
    JSON.stringify(await r.json(), null, 2);
}
</script>
</html>"""


@app.get("/", response_class=HTMLResponse)
def inicio():
    """Entrega la página HTML mínima de consulta."""
    return PAGINA


@app.get("/salud")
def salud():
    """Comprueba que la interfaz está levantada y muestra la URL destino de la API."""
    return {"estado": "ok", "api": API_URL}


@app.get("/preguntar")
def preguntar(texto: str):
    """Reenvía la consulta a POST /consulta de la API y propaga respuesta o error."""
    datos = json.dumps({"pregunta": texto}).encode("utf-8")
    peticion = urllib.request.Request(
        API_URL + "/consulta",
        data=datos,
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(peticion, timeout=5) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as err:
        return JSONResponse(json.loads(err.read()), status_code=err.code)
    except OSError:
        return JSONResponse(
            {
                "codigo": "api_no_disponible",
                "mensaje": "No se pudo contactar a la API.",
            },
            status_code=502,
        )
