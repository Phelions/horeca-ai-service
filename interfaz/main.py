"""Interfaz web mínima para ejecutivos HORECA que consulta a la API por red interna Compose.

La pregunta viaja en el cuerpo de un POST, no en la URL, para que el access log de
uvicorn no registre datos personales (H-03). El tiempo de espera hacia la API se lee
de API_TIMEOUT (30 s por omisión) porque Gemini tarda de 6 a 9 s por consulta, y un
corte por tiempo responde 504, distinto del 502 de una API caída (H-11).
"""

import json
import os
import urllib.error
import urllib.request

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel, ConfigDict

API_URL = os.environ.get("API_URL", "http://api:8000")
app = FastAPI(title="Interfaz HORECA AI Service", version="0.2.0")


def api_timeout() -> float:
    """Segundos de espera hacia la API: API_TIMEOUT o 30 por omisión."""
    try:
        valor = float(os.environ.get("API_TIMEOUT", "30"))
    except ValueError:
        return 30.0
    return valor if valor > 0 else 30.0


class Pregunta(BaseModel):
    """Cuerpo de POST /preguntar."""

    model_config = ConfigDict(extra="forbid")

    texto: str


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
  const salida = document.getElementById("r");
  salida.textContent = "Consultando...";
  const r = await fetch("/preguntar", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({texto: document.getElementById("q").value})
  });
  salida.textContent = JSON.stringify(await r.json(), null, 2);
}
</script>
</html>"""


@app.exception_handler(RequestValidationError)
async def entrada_invalida(request: Request, exc: RequestValidationError) -> JSONResponse:
    """422 con el mismo formato de la API y sin copiar el valor recibido (H-10)."""
    campos = []
    for err in exc.errors():
        partes = [p for p in err["loc"][1:] if isinstance(p, str)]
        campos.append({"campo": ".".join(partes) or "cuerpo", "problema": err["msg"]})
    return JSONResponse(
        status_code=422,
        content={
            "codigo": "entrada_invalida",
            "mensaje": "La peticion no cumple el formato esperado.",
            "campos": campos,
        },
    )


@app.get("/", response_class=HTMLResponse)
def inicio():
    """Entrega la página HTML mínima de consulta."""
    return PAGINA


@app.get("/salud")
def salud():
    """Comprueba que la interfaz está levantada, sin exponer la URL interna de la API."""
    return {"estado": "ok"}


def _es_timeout(err: BaseException) -> bool:
    if isinstance(err, TimeoutError):
        return True
    return isinstance(err, urllib.error.URLError) and isinstance(err.reason, TimeoutError)


@app.post("/preguntar")
def preguntar(pregunta: Pregunta):
    """Reenvía la consulta a POST /consulta de la API y propaga respuesta o error."""
    datos = json.dumps({"pregunta": pregunta.texto}).encode("utf-8")
    peticion = urllib.request.Request(
        API_URL + "/consulta",
        data=datos,
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(peticion, timeout=api_timeout()) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as err:
        return JSONResponse(json.loads(err.read()), status_code=err.code)
    except OSError as err:
        if _es_timeout(err):
            return JSONResponse(
                {
                    "codigo": "api_sin_respuesta",
                    "mensaje": "La API no respondio a tiempo: el modelo tardo mas de lo esperado.",
                },
                status_code=504,
            )
        return JSONResponse(
            {
                "codigo": "api_no_disponible",
                "mensaje": "No se pudo contactar a la API.",
            },
            status_code=502,
        )
