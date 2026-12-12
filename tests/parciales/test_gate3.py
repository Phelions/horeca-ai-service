"""Pruebas unitarias puras para rubrica_gate3.py y verificar_gate3.py (U3.7)."""

from pathlib import Path

import rubrica_gate3 as r
import verificar_gate3 as g


def perfectos() -> dict[str, tuple[int, int]]:
    return {nombre: (1, 1) for nombre in g.FUENTES}


def test_los_pesos_suman_cien():
    assert sum(c["peso"] for c in r.CRITERIOS) == 100


def test_toda_fuente_de_la_rubrica_existe_y_se_usa():
    usadas = {f for c in r.CRITERIOS for f in c["fuentes"]}
    usadas |= {f for nc in r.NO_COMPENSABLES for f in nc["fuentes"]}
    assert usadas == set(g.FUENTES)


def test_cada_fuente_apunta_a_un_archivo_que_existe():
    for nombre, (orden, _) in g.FUENTES.items():
        if "pytest" in orden:
            continue
        assert Path(orden[1]).is_file(), f"{nombre}: falta {orden[1]}"


def test_una_fuente_a_medias_resta_solo_su_parte():
    resultados = perfectos()
    resultados["readme"] = (4, 8)
    por_id = {c["id"]: p for c, p, _ in g.puntuar(resultados)}
    assert por_id["C7"] == 5 * (0.5 + 1) / 2
    assert por_id["C1"] == 10


def test_un_criterio_sin_evidencia_vale_cero():
    resultados = {
        f: v
        for f, v in perfectos().items()
        if f not in ("readme", "transferencia")
    }
    por_id = {c["id"]: p for c, p, _ in g.puntuar(resultados)}
    assert por_id["C7"] == 0


def test_un_secreto_expuesto_no_se_compensa_con_el_resto():
    resultados = perfectos()
    resultados["secretos"] = (4, 5)
    fallan = g.no_compensables_que_fallan(resultados)
    assert [nc["id"] for nc, _ in fallan] == ["NC-4"]
    assert g.decidir(95.0, fallan, [])[0] == "NO APRUEBA"


def test_sin_evidencia_de_un_no_compensable_tambien_falla():
    resultados = perfectos()
    del resultados["secretos"]
    fallan = g.no_compensables_que_fallan(resultados)
    assert "sin evidencia" in fallan[0][1]
    assert "NC-3" not in [nc["id"] for nc, _ in fallan]
    assert [i for i, _ in g.confirma_el_evaluador()] == ["NC-3", "NC-4"]


def test_decidir_aprueba_provisional_y_no_aprueba():
    assert g.decidir(100.0, [], [])[0] == "APRUEBA"
    assert g.decidir(100.0, [], ["stack"])[0] == "PROVISIONAL"
    assert g.decidir(59.9, [], [])[0] == "NO APRUEBA"


def test_nota_en_escala_1_a_7():
    assert g.nota(0) == 1.0
    assert g.nota(60) == 4.0
    assert g.nota(80) == 5.5
    assert g.nota(100) == 7.0


def test_leer_cifras_formatos():
    assert g.leer_cifras("8 de 8 comprobaciones cumplidas", 0) == (8, 8)
    assert g.leer_cifras("5 de 5 pasos cumplidos", 0) == (5, 5)
    assert g.leer_cifras("7 de 7 reglas cumplidas", 0) == (7, 7)
    assert g.leer_cifras("8 de 8 comprobaciones cumplidas", 1) == (8, 9)
    assert g.leer_cifras("12 passed, 1 warning in 0.5s", 0, True) == (12, 12)
    assert g.leer_cifras("1 failed, 9 passed in 0.5s", 1, True) == (9, 10)
    assert g.leer_cifras("ok", 0) == (1, 1)
    assert g.leer_cifras("error", 1) == (0, 1)
