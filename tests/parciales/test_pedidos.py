"""Pruebas parciales del componente estado_pedido en servicio.logica."""

from servicio.logica import estado_pedido


def test_pedido_en_transito():
    estado = estado_pedido("PED-1001")
    assert estado is not None
    assert "en transito" in estado


def test_pedido_entregado():
    estado = estado_pedido("PED-1002")
    assert estado is not None
    assert "entregado" in estado


def test_pedido_inexistente_devuelve_none():
    assert estado_pedido("PED-9999") is None


def test_no_corrige_identificadores_mal_escritos():
    assert estado_pedido("ped-1001") is None


def test_contrato_el_estado_es_texto_o_none():
    for pedido in ("PED-1001", "PED-1002", "PED-9999"):
        estado = estado_pedido(pedido)
        assert estado is None or isinstance(estado, str)
