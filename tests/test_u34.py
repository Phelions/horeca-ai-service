"""Pruebas unitarias y de integracion documental para la Unidad 3.4 (Bloques 39-41)."""

import subprocess

import registrar_ejecucion as re_u34
import verificar_ejecucion as ve
import verificar_parciales as vp
import verificar_registro as vr
from escenarios import ESCENARIOS


def test_escenarios_cumple_reglas_eje1():
    ok, _ = ve.escenarios_completos()
    assert ok
    assert len(ESCENARIOS) >= 10


def test_bitacora_cumple_reglas_eje2():
    ok, msg = ve.bitacora_completa()
    assert ok, msg


def test_verificar_parciales_pasa_5_de_5():
    assert vp.ejecutar() is True


def test_armar_registro_conserva_secciones_manuales():
    inicial = re_u34.armar("ZONA_1", "")
    manual_editado = inicial.replace(
        "[COMPLETAR] Lo que viste al ejecutar y que las cifras no dicen.",
        "Observacion manual conservada tras regenerar la zona automatica.",
    )
    regenerado = re_u34.armar("ZONA_2", manual_editado)
    assert "ZONA_2" in regenerado
    assert "ZONA_1" not in regenerado
    assert "Observacion manual conservada tras regenerar la zona automatica." in regenerado


def test_verificar_registro_en_repo_temporal(tmp_path, monkeypatch):
    subprocess.run(["git", "init"], cwd=tmp_path, check=True, capture_output=True)
    subprocess.run(
        ["git", "config", "user.email", "test@horeca.local"],
        cwd=tmp_path,
        check=True,
        capture_output=True,
    )
    subprocess.run(
        ["git", "config", "user.name", "Test HORECA"],
        cwd=tmp_path,
        check=True,
        capture_output=True,
    )
    (tmp_path / "app.py").write_text("x = 1\n", encoding="utf-8")
    subprocess.run(["git", "add", "app.py"], cwd=tmp_path, check=True, capture_output=True)
    subprocess.run(
        ["git", "commit", "-m", "init"], cwd=tmp_path, check=True, capture_output=True
    )
    sha = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"],
        cwd=tmp_path,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()

    filas = "\n".join(f"| {e['id']} | {e['categoria']} | pasa |" for e in ESCENARIOS)
    n = len(ESCENARIOS)
    doc = (
        "# Registro de ejecución\n\n"
        "<!-- AUTO:INICIO -->\n"
        "## Ejecución\n\n"
        "| Campo | Valor |\n|---|---|\n"
        f"| Commit del código | {sha} (sin cambios) |\n\n"
        "## Resultados\n\n"
        f"- Escenarios: {n} de {n} cumplidos (por la interfaz).\n"
        "- Pruebas automáticas: 190 pasan, 0 fallan.\n\n"
        "| Escenario | Categoría | Resultado |\n|---|---|---|\n"
        f"{filas}\n"
        "<!-- AUTO:FIN -->\n\n"
        "## Qué se observó\n"
        "Las 14 respuestas llegaron por la interfaz y la API en el primer intento.\n\n"
        "## Qué no se probó\n"
        "El modelo real Gemini ni la base vectorial Chroma en vivo; corrio con ModeloSimulado.\n\n"
        "## Siguiente paso\n"
        "Ejecutar la matriz de pruebas con escenarios validos, invalidos y de borde.\n"
    )
    reg_path = tmp_path / "docs" / "registro_ejecucion.md"
    reg_path.parent.mkdir(parents=True, exist_ok=True)
    reg_path.write_text(doc, encoding="utf-8")

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(vr, "REGISTRO", reg_path)
    assert vr.ejecutar() is True

    # Verifica deteccion de REG-2 y REG-6
    ok_manual, _ = vr.manual_completo(doc.replace("Las 14 respuestas", "[COMPLETAR]"))
    assert ok_manual is False

    ok_sec, _ = vr.sin_secretos(doc + "\nGEMINI_API_KEY=demo123\n")
    assert ok_sec is False
