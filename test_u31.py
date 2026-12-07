"""Pruebas automatizadas de la Unidad 3.1 (Bloques 33 y 34): ficha funcional, plan y presupuesto."""

from __future__ import annotations

from pathlib import Path

import crear_ficha
import ficha_datos
import presupuesto_alcance
import verificar_ficha
import verificar_ficha_completa


def test_a_verificar_ficha_real_sin_errores_ni_avisos():
    texto = Path("docs/ficha_diseno_funcional.md").read_text(encoding="utf-8")
    errores, avisos = verificar_ficha.verificar(texto)
    assert errores == []
    assert avisos == []


def test_b_cargar_datos_estructurados_ficha_real():
    ficha = ficha_datos.cargar("docs/ficha_diseno_funcional.md")
    assert len(ficha["rf"]) == 7
    assert len(ficha["rnf"]) == 4
    assert len(ficha["criterios"]) == 11
    assert len(ficha["hitos"]) == 5
    assert sum(h["horas"] for h in ficha["hitos"]) == 22.5
    assert ficha["disponibles"] == 30.0
    assert ficha["margen"] == 6.0


def test_c_verificar_ficha_completa_y_revision_real():
    ficha = ficha_datos.cargar("docs/ficha_diseno_funcional.md")
    assert verificar_ficha_completa.verificar_pendientes(ficha) == []
    errores_ca, avisos_ca = verificar_ficha_completa.verificar_criterios(ficha)
    assert errores_ca == []
    assert avisos_ca == []
    assert verificar_ficha_completa.verificar_plan(ficha) == []
    assert verificar_ficha_completa.verificar_revision("docs/revision_alcance.md") == []


def test_d_deteccion_defectos_en_ficha_y_revision(tmp_path, monkeypatch):
    docs_dir = tmp_path / "docs"
    docs_dir.mkdir()
    (docs_dir / "diagrama_arquitectura.png").write_bytes(b"PNG_FAKE")
    monkeypatch.chdir(tmp_path)

    errores_esq, _ = verificar_ficha.verificar(crear_ficha.ESQUELETO)
    assert len(errores_esq) == 3
    assert all("[COMPLETAR]" in err for err in errores_esq)

    ficha_base = """# Ficha de Diseño Funcional

## 1. Problema de negocio
Un equipo de compras responde 50 consultas semanales (estimación) buscando a mano en PDFs durante 10 minutos. Se espera responder en menos de 1 minuto.

## 2. Requerimientos y alcance (MVP)
### Requerimientos funcionales
- RF-01: Consultar por HTTP.
- RF-02: Citar fuente.
- RF-03: Reconstruir índice.
### Requerimientos no funcionales
- RNF-01: Responder en menos de 5 s en 9 de 10 pruebas.
- RNF-02: No registrar texto crudo en 10 consultas.
### Alcance
Imprescindible: RF-01, RF-02, RF-03
Deseable:
Fuera de alcance:

## 3. Arquitectura de la solución
Diagrama: docs/diagrama_arquitectura.png

## 4. Criterios de aceptación
- CA-01 (RF-01): Envia pregunta "hola" y recibe JSON.
- CA-02 (RF-02): Cita "doc.pdf" en respuesta.
- CA-03 (RF-03): Reconstruye "vectorstore/" con 1 comando.
- CA-04 (RNF-01): Responde en menos de 5 s en 10 pruebas.
- CA-05 (RNF-02): Sin texto crudo en 10 consultas.
- CA-06 (RF-01): Ante entrada vacia devuelve codigo 422.

## 5. Plan de construcción por hitos
Horas disponibles: 20 h
Margen de imprevistos: 4 h
- H1 (10 h): Servicio HTTP. Cubre: RF-01, RF-02. Se comprueba con: CA-01, CA-02.
- H2 (8 h): Indice y pruebas. Cubre: RF-03, RNF-01, RNF-02. Se comprueba con: CA-03, CA-04, CA-05.
- H3 (2 h): Pruebas finales. Cubre: RF-01. Se comprueba con: CA-01.
"""
    ruta_ficha = docs_dir / "ficha_diseno_funcional.md"
    ruta_ficha.write_text(ficha_base, encoding="utf-8")
    ficha_def = ficha_datos.cargar(str(ruta_ficha))
    errores_plan = verificar_ficha_completa.verificar_plan(ficha_def)
    assert any("los hitos suman" in e for e in errores_plan)
    assert any("no lo comprueba ningun hito" in e for e in errores_plan)

    ruta_rev = docs_dir / "revision_alcance.md"
    ruta_rev.write_text(
        "# Revisión del alcance\n"
        "- Hallazgo 1 (criterio 1): falta estimación.\n"
        " Decisión: aceptado. Cambio: agregada.\n"
        "- Hallazgo 2 (criterio 4): falta caso negativo.\n"
        "  Decisión: aceptado. Cambio: agregado.\n",
        encoding="utf-8",
    )
    errores_rev = verificar_ficha_completa.verificar_revision(str(ruta_rev))
    assert any("cada hallazgo necesita su linea 'Decisión:'" in e for e in errores_rev)


def test_e_presupuesto_alcance_recorta_mvp_esperado():
    dentro, fuera, usado = presupuesto_alcance.recortar(
        presupuesto_alcance.funcionalidades
    )
    ids_dentro = {f["id"] for f in dentro}
    assert ids_dentro == {"RF-01", "RF-02", "RF-03", "RF-04", "RNF-03"}
    assert usado == 13.5
    assert len(fuera) == 3
