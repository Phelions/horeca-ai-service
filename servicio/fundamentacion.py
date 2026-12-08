"""Comprueba que una respuesta se apoya en los fragmentos recuperados (Bloque 43).

Son reglas mecanicas: detectan cifras en digitos, nombres de documento y
respuestas sin ningun fragmento. No ven afirmaciones agregadas sin cifras ni
cifras escritas con letras.
"""

import re

CIFRAS = re.compile(r"\d+")
DOCUMENTOS = re.compile(r"[\w\-/]+\.(?:pdf|docx?|txt|md|py)", re.I)


def problemas_de_respaldo(
    respuesta: str,
    fragmentos: list[dict[str, str]],
    sin_informacion: str,
) -> list[tuple[str, str]]:
    """Devuelve (codigo, detalle) por problema detectado; lista vacia si cuadra."""
    problemas: list[tuple[str, str]] = []
    if not fragmentos and respuesta != sin_informacion:
        problemas.append(("sin_respaldo", "responde sin ningun fragmento"))

    apoyo = " ".join(f["texto"] for f in fragmentos)
    cifras_apoyo = set(CIFRAS.findall(apoyo))
    sin_nombres = DOCUMENTOS.sub("", respuesta)
    for cifra in dict.fromkeys(CIFRAS.findall(sin_nombres)):
        if cifra not in cifras_apoyo:
            problemas.append(("cifra_inventada", f"{cifra} no esta en el apoyo"))

    fuentes = {f["fuente"] for f in fragmentos}
    for nombre in dict.fromkeys(DOCUMENTOS.findall(respuesta)):
        if nombre not in fuentes:
            problemas.append(("fuente_inventada", f"{nombre} no se recupero"))

    return problemas
