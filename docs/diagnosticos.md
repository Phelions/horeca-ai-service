# Diagnósticos de integración — HORECA AI Service

## Fallo 1: 500 al consultar políticas HORECA

- Sintoma: la interfaz (`/preguntar`) y la API (`POST /consulta`) responden `500 error_interno`.
- Donde se rompio: `recuperar` entregó la clave `"contenido"` en lugar de `"texto"`.
- Causa: renombre de un campo en el productor sin actualizar el contrato compartido ni al consumidor (`construir_prompt`).
- Arreglo: `recuperar` vuelve a devolver `{"fuente": ..., "texto": ...}`.
- Que lo evita: guardia `exigir(list[Fragmento], fragmentos, "recuperar")` en la frontera y `tests/parciales/test_contratos.py`.
