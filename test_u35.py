"""Pruebas de integracion y verificacion de QA/seguridad para Unidad 3.5 (Bloques 42-43)."""

import registrar_alucinaciones as ra
import verificar_matriz as vm
import verificar_mitigaciones as vmit
import verificar_riesgos as vr


def test_verificar_matriz_pasa_6_de_6():
    assert vm.main([]) == 0


def test_registrar_alucinaciones_sin_pendientes():
    assert ra.main([]) == 0


def test_verificar_mitigaciones_pasa_17_de_17_y_solo_salida():
    assert vmit.main([]) == 0
    assert vmit.main(["--solo-salida"]) == 0


def test_verificar_riesgos_pasa_6_de_6():
    assert vr.main() == 0
