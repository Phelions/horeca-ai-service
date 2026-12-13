# Revisión cruzada del Gate 3: hallazgos y arreglos

Revisor: José Latorre (revisión entre pares sobre el commit `20582eb` de `main`).
Arreglos: rama `fix/revision-cruzada`, 2026-12-13.

Cada arreglo tiene su prueba en [`tests/test_revision_cruzada.py`](../tests/test_revision_cruzada.py) (28 pruebas, nombradas por hallazgo). La suite completa pasa 321 de 321 y `verificar_gate3.py --con-docker` aprueba.

| Hallazgo | Qué pasaba | Qué se cambió | Cómo se comprobó |
|---|---|---|---|
| H-01 | En modo real dentro de Docker, el usuario `app` no podía escribir `/app/vectorstore` y `/consulta` respondía 500. | `Dockerfile` crea `/app/vectorstore` con dueño `app` antes de `USER app`. `indexar_corpus.py` acepta `HORECA_VECTORSTORE_DIR` y usa una ruta absoluta. `/salud` informa `"indice": "escribible"` o `"sin_permisos"` en modo real. | Dentro del contenedor, como `app`, Chroma escribe y lee una colección en `/app/vectorstore`. Pruebas `test_h01_*`. |
| H-02 | El camino real saltaba el filtro de entrada, la limpieza de salida y la fundamentación. | `servicio/logica.py` aplica el filtro antes de elegir el modelo; el camino real limpia la salida y descarta respuestas sin citas o con cifras sin respaldo. | Pruebas `test_h02_*` con un doble del modelo: una inyección no llega al modelo, una cifra inventada se descarta y una respuesta respaldada pasa con su fuente. |
| H-03 | La interfaz recibía la pregunta en la URL (`GET /preguntar?q=`), y el access log guardaba datos personales. | `POST /preguntar` con cuerpo JSON (`{"texto": ...}`); el GET responde 405. | En Docker, una pregunta con un RUT no aparece en `docker compose logs api interfaz` (0 coincidencias). |
| H-04 | Una orden pendiente o aprobada se podía volver a solicitar, y se podía emitir dos veces. | `POST /aprobaciones` responde 409 `orden_existente`; solo una orden rechazada se puede proponer de nuevo. | En Docker, la segunda solicitud de `OC-3001` responde 409. Pruebas `test_h04_*`. |
| H-05 | `src/main.py` sin clave terminaba con un traceback, y en una consola Windows fallaba por el emoji. | Mensaje claro en stderr, código de salida 1 y salida en UTF-8. | `test_h05_gate1_sin_clave_termina_sin_traceback` con la consola en cp1252. |
| H-06 | `load_dotenv(override=True)` pisaba las variables del sistema con `.env`, y una prueba fallaba con `.env` vacío. | `load_dotenv()` sin `override` en los cuatro módulos. | Antes 292 de 293 con `.env` vacío; ahora 321 de 321. |
| H-07 | Scripts con `subprocess` y carpetas temporales fallaban en Windows (cp1252 y archivos bloqueados). | `encoding="utf-8", errors="replace"` en los `subprocess.run` y `ignore_cleanup_errors=True` en las carpetas temporales. | Revisado en Linux; no se probó en un Windows real. |
| H-08 | La imagen base `python:3.14-slim` no fijaba la versión de parche. | `python:3.14.11-slim` en ambos `Dockerfile`. | `test_h08_imagenes_fijadas_a_una_version_de_parche` y construcción en Docker. |
| H-09 | Cualquiera podía aprobar órdenes. | Clave opcional `HORECA_CLAVE_APROBADOR`: si se define, las aprobaciones exigen la cabecera `X-Clave-Aprobador` (401 si falta). El estado sigue en memoria y se declara en el README. | `test_h09_con_clave_de_aprobador_se_exige_la_cabecera`. |
| H-10 | Huella SHA-256 sin sal, campos desconocidos aceptados, 422 de la interfaz con otro formato y `/salud` de la interfaz con la URL interna. | HMAC-SHA256 con `HORECA_HUELLA_SAL` opcional, `extra="forbid"` en `/consulta` y en la interfaz, 422 uniforme sin eco y `/salud` solo con el estado. | Pruebas `test_h10_*`. |
| H-11 | La interfaz esperaba 5 s a la API; Gemini tarda de 6 a 9 s y la interfaz respondía 502. | `API_TIMEOUT` (30 s por omisión); un corte por tiempo responde 504 `api_sin_respuesta`, distinto del 502 de una API caída. `HORECA_DEMORA_SIMULADA_S` permite ensayar la latencia sin clave. | En Docker con demora de 8 s: 200 en 8,0 s; con `API_TIMEOUT=3`: 504 en 3,0 s. Pruebas `test_h11_*`. |
| H-12 | Las fuentes listaban todos los fragmentos recuperados, no los citados. | `fuentes_citadas()` devuelve solo las fuentes con marca `[n]`, y el servicio devuelve los fragmentos para la fundamentación. | Pruebas `test_h12_*`. |
| H-13 | El costo usaba una tarifa antigua y los tokens del chat model quedaban en cero. | Tarifa de 0,00075 y 0,00375 USD por 1000 tokens; el registro lee `usage_metadata` del mensaje generado. | 338 + 1803 tokens dan 0,0070 USD (`test_h13_*`). |

## Lo que no se pudo comprobar

- No había una clave de Gemini en el entorno de revisión, así que el camino real con Gemini en vivo (H-01, H-02, H-11, H-12 y H-13) se probó con dobles del modelo y con la demora simulada. Antes de la entrega conviene una corrida con la clave real: `HORECA_USAR_API_REAL=true`, una consulta por la interfaz y `docker compose logs api`.
- Los arreglos de portabilidad (H-05, H-07) se probaron en Linux, no en un Windows real.

## Decisiones que quedan como están

- El corpus sigue incluyendo archivos `.py` y pruebas como fuentes. Sacarlos cambia la recuperación y muchos verificadores; queda para después de la entrega.
- Mejorar la precisión@3 y las cantidades aproximadas necesita corridas con Gemini real.
- Una imagen más liviana (dependencias solo de la API) queda fuera de esta entrega.
