"""Pruebas de integracion documental para la Unidad 3.6 (Bloques 44-45)."""

import contar_friccion as cf
import generar_api_md as api_md
import verificar_decisiones as vdec
import verificar_readme as vr
import verificar_transferencia as vtra


def test_contar_friccion_readme_completo():
    assert cf.main(["--readme", "README.md"]) == 0


def test_generar_api_md_al_dia(monkeypatch):
    # Otros tests importan modulos que ejecutan load_dotenv() al cargar.
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("HORECA_USAR_API_REAL", raising=False)
    monkeypatch.setenv("ENTORNO", "desarrollo")
    assert api_md.main(["--comprobar"]) == 0


def test_verificar_transferencia_6_de_6():
    assert vtra.main() == 0


def test_verificar_decisiones_7_de_7():
    assert vdec.main() == 0


def test_verificar_readme_reglas_estaticas():
    texto = vr.README.read_text(encoding="utf-8")
    for fn in (
        vr.secciones_presentes,
        vr.variables,
        vr.comandos_validos,
        vr.rutas_validas,
        vr.puertos,
        vr.sin_secretos,
        vr.version_de_python,
    ):
        ok, evidencia = fn(texto)
        assert ok, evidencia
    assert "python -m pytest -q" in texto
