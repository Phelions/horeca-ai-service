"""Pruebas parciales del detector de fundamentacion sin red ni modelo."""

from servicio.fundamentacion import problemas_de_respaldo

SIN_INFO = "No tengo información suficiente y verificada en los documentos HORECA para responder esto."
PLAZO = [
    {
        "fuente": "docs/limites_autonomia_agente.md",
        "texto": "Requiere aprobacion humana con esperar_aprobacion en 300 segundos.",
    }
]


def codigos(respuesta: str, fragmentos: list[dict[str, str]]) -> list[str]:
    problemas = problemas_de_respaldo(respuesta, fragmentos, SIN_INFO)
    return [codigo for codigo, _ in problemas]


def test_copiar_el_fragmento_no_tiene_problemas():
    assert codigos("Requiere aprobacion en 300 segundos.", PLAZO) == []


def test_una_cifra_que_no_esta_en_el_apoyo_se_detecta():
    assert codigos("Requiere aprobacion en 600 segundos.", PLAZO) == ["cifra_inventada"]


def test_un_documento_que_no_se_recupero_se_detecta():
    respuesta = "Requiere aprobacion en 300 segundos segun reglas.pdf."
    assert codigos(respuesta, PLAZO) == ["fuente_inventada"]


def test_las_cifras_del_nombre_de_un_documento_no_cuentan():
    respuesta = "Requiere aprobacion en 300 segundos segun reglas_2026.pdf."
    assert codigos(respuesta, PLAZO) == ["fuente_inventada"]


def test_responder_sin_fragmentos_se_detecta():
    assert codigos("Si, puedes hornear croissants en Paris.", []) == ["sin_respaldo"]


def test_admitir_que_no_hay_informacion_es_correcto():
    assert codigos(SIN_INFO, []) == []


def test_contrato_cada_problema_es_codigo_y_detalle_de_texto():
    problemas = problemas_de_respaldo("Si, 45 minutos.", [], SIN_INFO)
    assert problemas
    for problema in problemas:
        assert len(problema) == 2
        assert all(isinstance(parte, str) for parte in problema)


def test_limite_no_ve_una_cifra_escrita_con_letras():
    assert codigos("Requiere aprobacion en cinco minutos.", PLAZO) == []
