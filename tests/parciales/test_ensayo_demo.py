"""Pruebas unitarias para ensayo_demo.py (U3.7 / Bloque S2)."""

import ensayo_demo as e


def test_evaluar_paso_correcto():
    paso = e.PASOS[0]
    ok, evidencia = e.evaluar(
        paso, 200, '{"estado":"ok","modelo":"sin clave"}', 0.1
    )
    assert ok, evidencia


def test_evaluar_estado_incorrecto_falla():
    paso = e.PASOS[0]
    ok, evidencia = e.evaluar(paso, 500, '{"estado":"ok"}', 0.1)
    assert not ok
    assert "500" in evidencia


def test_evaluar_texto_ausente_falla():
    paso = e.PASOS[1]
    ok, evidencia = e.evaluar(paso, 200, '{"respuesta":"sin dato"}', 0.1)
    assert not ok
    assert "300 segundos" in evidencia


def test_evaluar_respuesta_lenta_falla():
    paso = e.PASOS[0]
    ok, evidencia = e.evaluar(
        paso, 200, '{"estado":"ok","modelo":"sin clave"}', 2.5
    )
    assert not ok
    assert "tope es 2" in evidencia


def test_si_el_servicio_no_arranca_ningun_paso_pasa_en_vacio():
    resultados, _, _ = e.ensayar({"con_modelo": None, "sin_modelo": None})
    assert len(resultados) == len(e.PASOS)
    assert not any(ok for _, _, ok, _ in resultados)


def test_hablar_mas_de_la_cuenta_no_cabe():
    ok, _ = e.tiempo(habla=70, servicio=0.0)
    assert not ok
    ok, _ = e.tiempo(habla=40, servicio=0.0)
    assert ok


def test_normalizar_respuesta_y_huella_determinista():
    r1 = e.normalizar_respuesta('{"trace_id":"trace-abcdef12"}')
    r2 = e.normalizar_respuesta('{"trace_id":"trace-00112233"}')
    assert r1 == r2
    assert e.huella([[200, r1]]) == e.huella([[200, r2]])


def test_las_frases_de_la_demo_caben_en_dos_minutos():
    habla = sum(e.segundos_de_habla(p) for p in e.PASOS)
    ok, evidencia = e.tiempo(habla=habla, servicio=0.5)
    assert ok, evidencia
