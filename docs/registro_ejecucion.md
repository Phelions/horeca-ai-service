# Registro de ejecución

<!-- AUTO:INICIO -->
## Ejecución

| Campo | Valor |
|---|---|
| Fecha (UTC) | 2026-12-13 21:03:51 |
| Commit del código | 9c9e986 (sin cambios) |
| Python | 3.13.18 |
| Imágenes | horeca-ai-service/api:0.3 (healthy), horeca-ai-service/interfaz:0.1 (healthy) |

## Componentes

| Componente | Modo | Detalle |
|---|---|---|
| Interfaz web | real | contenedor horeca-ai-service/interfaz |
| API | real | contenedor horeca-ai-service/api |
| Recuperación | simulado | manual HORECA en memoria (servicio/cadena.py) |
| Modelo | simulado | ModeloSimulado, sin red ni clave |
| Datos de pedidos | simulado | PEDIDOS_SIMULADOS en servicio/logica.py |

## Resultados

- Escenarios: 14 de 14 cumplidos (por la interfaz).
- Pruebas automáticas: 321 pasan, 0 fallan.
- Ajustes: 4 iteraciones, 3 conservadas (ver docs/bitacora_ajustes.md).

| Escenario | Categoría | Resultado |
|---|---|---|
| E-01 | frecuente | pasa |
| E-02 | frecuente | pasa |
| E-03 | variante | pasa |
| E-04 | variante | pasa |
| E-05 | variante | pasa |
| E-06 | variante | pasa |
| E-07 | compuesta | pasa |
| E-08 | fuera de alcance | pasa |
| E-09 | fuera de alcance | pasa |
| E-10 | sin mezcla | pasa |
| E-11 | error esperado | pasa |
| E-12 | error esperado | pasa |
| E-13 | control | pasa |
| E-14 | control | pasa |
<!-- AUTO:FIN -->

## Qué se observó
Las 14 respuestas llegaron por la interfaz web (`/preguntar`) y por la API (`POST /consulta`) con resultados idénticos en dos corridas seguidas (7-48 ms). La recuperación por palabras clave sigue siendo sensible a colisiones de términos (por ejemplo `"insumos"` con el parser de pedidos) y a sinónimos no contemplados.

## Qué no se probó
No se probó el modelo real de Gemini ni la recuperación semántica contra ChromaDB en vivo (`HORECA_USAR_API_REAL` permaneció en `false`): el modelo (`ModeloSimulado`), la recuperación en memoria y los datos de pedidos (`PEDIDOS_SIMULADOS`) son simulados, y tampoco se probó concurrencia multiusuario.

## Siguiente paso
Ejecutar la Matriz de Pruebas con escenarios válidos, inválidos y de borde (Bloque 42) y validar el comportamiento con el cliente real de Gemini habilitado en entorno controlado.
