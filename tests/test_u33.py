"""Pruebas automatizadas offline de la Unidad 3.3 (configuración, interfaz, Dockerfiles y entrega)."""

from __future__ import annotations

import io
import json
import urllib.error
from fastapi.testclient import TestClient

import buscar_secretos
import verificar_dockerfile
import verificar_entrega
from interfaz import main as interfaz_main
from servicio import config
from servicio.main import app


def test_config_lectura_perezosa_y_endpoint_salud(monkeypatch):
    cliente = TestClient(app)

    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("ENTORNO", raising=False)
    assert config.modelo_configurado() is False
    assert config.entorno() == "desarrollo"

    r_sin = cliente.get("/salud")
    assert r_sin.status_code == 200
    assert r_sin.json() == {
        "estado": "ok",
        "entorno": "desarrollo",
        "modelo": "sin clave",
    }

    monkeypatch.setenv("GEMINI_API_KEY", "clave-prueba-no-real")
    monkeypatch.setenv("ENTORNO", "produccion")
    assert config.modelo_configurado() is True
    assert config.clave_modelo() == "clave-prueba-no-real"

    r_con = cliente.get("/salud")
    assert r_con.status_code == 200
    assert r_con.json() == {
        "estado": "ok",
        "entorno": "produccion",
        "modelo": "configurado",
    }


def test_interfaz_web_html_salud_y_manejo_errores(monkeypatch):
    cliente = TestClient(interfaz_main.app)

    r_home = cliente.get("/")
    assert r_home.status_code == 200
    assert "HORECA AI Service" in r_home.text

    r_salud = cliente.get("/salud")
    assert r_salud.status_code == 200
    assert r_salud.json()["estado"] == "ok"

    class _RespFake:
        def __init__(self, payload: dict):
            self._data = json.dumps(payload).encode("utf-8")

        def read(self):
            return self._data

        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return False

    monkeypatch.setattr(
        interfaz_main.urllib.request,
        "urlopen",
        lambda *_a, **_kw: _RespFake(
            {"respuesta": "Ok [1]", "fuentes": ["manual.md"], "trace_id": "trace-1"}
        ),
    )
    r_ok = cliente.get("/preguntar", params={"texto": "¿Cuál es el plazo?"})
    assert r_ok.status_code == 200
    assert r_ok.json()["fuentes"] == ["manual.md"]

    def _http_err(*_a, **_kw):
        raise urllib.error.HTTPError(
            "http://api:8000/consulta",
            422,
            "Unprocessable Entity",
            {},
            io.BytesIO(b'{"codigo":"entrada_invalida","mensaje":"corta"}'),
        )

    monkeypatch.setattr(interfaz_main.urllib.request, "urlopen", _http_err)
    r_422 = cliente.get("/preguntar", params={"texto": "a"})
    assert r_422.status_code == 422
    assert r_422.json()["codigo"] == "entrada_invalida"

    def _conn_err(*_a, **_kw):
        raise OSError("connection refused")

    monkeypatch.setattr(interfaz_main.urllib.request, "urlopen", _conn_err)
    r_502 = cliente.get("/preguntar", params={"texto": "hola"})
    assert r_502.status_code == 502
    assert r_502.json()["codigo"] == "api_no_disponible"


def test_dockerfiles_cumplen_todas_las_reglas():
    assert verificar_dockerfile.ejecutar("Dockerfile") is True
    assert verificar_dockerfile.ejecutar("interfaz/Dockerfile") is True


def test_secretos_y_entrega_documental_offline():
    for fn in (
        buscar_secretos.archivos_limpios,
        buscar_secretos.env_ignorado,
        buscar_secretos.env_no_versionado,
        buscar_secretos.ejemplo_sin_valores,
    ):
        ok, detalle = fn()
        assert ok, detalle

    for fn in (
        verificar_entrega.readme_con_secciones,
        verificar_entrega.variables_documentadas,
        verificar_entrega.archivos_existentes,
        verificar_entrega.puertos_documentados,
        verificar_entrega.revision_valida,
    ):
        ok, detalle = fn()
        assert ok, detalle
