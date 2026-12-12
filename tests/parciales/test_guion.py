"""Pruebas unitarias para medir_guion.py (U3.7 / Bloque S2)."""

import re

import medir_guion as m

TEXTO = m.GUION.read_text(encoding="utf-8")
DICE = int(re.search(r"(\d+)\s+pruebas", TEXTO).group(1))


def test_el_guion_del_proyecto_cumple_las_reglas_baratas():
    for regla in (
        m.secciones_y_tiempo,
        m.palabras_por_seccion,
        m.identificadores,
        m.riesgos_mayores,
        m.diapositivas,
        m.demo_coincide,
        m.pendientes_y_secretos,
    ):
        ok, evidencia = regla(TEXTO)
        assert ok, evidencia


def test_una_seccion_que_no_cabe_en_su_tiempo_falla():
    largo = TEXTO.replace(
        "## 2. Arquitectura",
        "Otra frase de relleno. " * 12 + "\n\n## 2. Arquitectura",
    )
    ok, evidencia = m.palabras_por_seccion(largo)
    assert not ok
    assert "problema" in evidencia


def test_un_tiempo_que_no_suma_ocho_falla():
    ok, evidencia = m.secciones_y_tiempo(
        TEXTO.replace("## 2. Arquitectura (2 min)", "## 2. Arquitectura (3 min)")
    )
    assert not ok
    assert "9" in evidencia


def test_un_identificador_inexistente_falla():
    ok, evidencia = m.identificadores(TEXTO.replace("D-06", "D-09"))
    assert not ok
    assert "D-09" in evidencia


def test_ped_1001_no_se_confunde_con_un_identificador():
    assert m.citados("El pedido PED-1001 esta en transito.") == set()


def test_falta_un_riesgo_mayor_falla():
    ok, evidencia = m.riesgos_mayores(TEXTO.replace("R-06", "R-02"))
    assert not ok
    assert "R-06" in evidencia


def test_una_cifra_vieja_falla(monkeypatch):
    monkeypatch.setattr(m, "pruebas_que_pasan", lambda: DICE + 1)
    ok, evidencia = m.cifras(TEXTO)
    assert not ok
    assert f"dice {DICE} pruebas y hay {DICE + 1}" in evidencia


def test_las_cifras_vigentes_pasan(monkeypatch):
    monkeypatch.setattr(m, "pruebas_que_pasan", lambda: DICE)
    ok, evidencia = m.cifras(TEXTO)
    assert ok, evidencia


def test_un_guion_sin_cifras_no_pasa_en_vacio():
    ok, _ = m.cifras("Un guion sin numeros.")
    assert not ok


def test_tecnologia_no_construida_falla():
    ok, evidencia = m.tecnologias(TEXTO + "\nUsamos Redis para cache.\n")
    assert not ok
    assert "Redis" in evidencia


def test_demasiadas_diapositivas_falla():
    extra = "\n".join(
        f"| {n} | Cierre | Extra {n} |" for n in (7, 8, 9)
    )
    ok, evidencia = m.diapositivas(TEXTO.rstrip() + "\n" + extra + "\n")
    assert not ok
    assert "9 diapositivas" in evidencia


def test_demo_con_paso_distinto_falla():
    ok, evidencia = m.demo_coincide(
        TEXTO.replace("- PASO-1 Servicio vivo", "- PASO-1 Otro titulo")
    )
    assert not ok
    assert "PASO-1" in evidencia


def test_demo_con_paso_de_menos_falla():
    ok, evidencia = m.demo_coincide(
        TEXTO.replace("- PASO-7 Una falla honesta sin modelo\n", "")
    )
    assert not ok
    assert "6 pasos" in evidencia


def test_demo_sin_pasos_falla():
    sin_lista = re.sub(r"^- PASO-\d+ .+\n", "", TEXTO, flags=re.M)
    ok, _ = m.demo_coincide(sin_lista)
    assert not ok


def test_pendientes_y_secretos_detectan_ambos():
    ok_p, _ = m.pendientes_y_secretos(TEXTO + "\n[COMPLETAR] cierre\n")
    assert not ok_p
    ok_s, _ = m.pendientes_y_secretos(
        TEXTO + "\nGEMINI_API_KEY" + "=abcdefgh1234\n"
    )
    assert not ok_s
