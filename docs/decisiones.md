# Decisiones de arquitectura — HORECA AI Service

Cada decisión documenta qué se decidió, por qué, qué se descartó y qué costo implica. El `README.md` las resume; aquí vive el detalle auditable.

## D-01 Recuperación por palabras clave en modo simulado, RAG en modo real
- **Estado:** vigente
- **Contexto:** La suite de pruebas y la demostración offline requieren resultados deterministas, sin red ni claves externas, mientras que el modo real utiliza ChromaDB y Gemini.
- **Decisión:** Por omisión (`HORECA_USAR_API_REAL=false`) `servicio/cadena.py` recupera fragmentos comparando palabras clave sin tildes (NFD) ni mayúsculas.
- **Alternativas descartadas:** Exigir embeddings reales en cada test: rompería el aislamiento y la repetibilidad. Usar solo búsqueda literal con tildes compuestas: fallaba ante texto copiado en NFD (`MP-07`).
- **Costo:** En modo simulado no distingue el sentido de una palabra ni reconoce sinónimos ni otros idiomas. Lo declaran `LIM-01` y `LIM-02`.

## D-02 Modelo simulado por omisión y falla explícita 503 en modo real
- **Estado:** vigente
- **Contexto:** Un servicio sin clave no debe impedir las pruebas locales ni responder silenciosamente con otro modelo cuando el usuario pide explícitamente el modelo real.
- **Decisión:** `ModeloSimulado` atiende por omisión. Con `HORECA_USAR_API_REAL=true` y sin `GEMINI_API_KEY`, `GET /salud` y `POST /consulta` responden `503` con el motivo explícito.
- **Alternativas descartadas:** Caer siempre en silencio al simulado: ocultaría configuraciones incompletas. Exigir `GEMINI_API_KEY` al importar: impediría ejecutar el repositorio sin clave.
- **Costo:** Quien activa el modo real sin configurar la clave recibe un error `503` en vez de una respuesta aproximada.

## D-03 Un contrato en cada borde y errores uniformes sin eco de datos
- **Estado:** vigente
- **Contexto:** Los datos de entrada del comprador no son confiables y los fallos entre componentes deben diagnosticarse rápido sin filtrar información sensible.
- **Decisión:** Pydantic valida cada entrada HTTP y `exigir()` valida las fronteras de `servicio/cadena.py` (`extra="forbid"`); todos los errores comparten `codigo`, `mensaje` y `campos` sin repetir valores.
- **Alternativas descartadas:** Validar únicamente en el endpoint HTTP: un cambio interno de esquema pasaría silenciosamente. Devolver excepciones crudas: filtraría trazas o valores sensibles.
- **Costo:** Más código de validación por componente y mensajes nativos de Pydantic en inglés, visibles en `E-04` y `E-07` de `docs/api.md`.

## D-04 Defensa en capas y registro sin texto crudo
- **Estado:** vigente
- **Contexto:** Una sola regla de entrada se evade fácilmente y una instrucción en el prompt no obliga por sí sola a un modelo generativo.
- **Decisión:** Se aplica filtro de entrada (`servicio/seguridad.py`), descarte de fragmentos sospechosos (`logging_rag.py` y `servicio/cadena.py`), limpieza de salida, verificación de fundamentación (`servicio/fundamentacion.py`) y logs JSON solo con longitud, conteos y huella SHA-256.
- **Alternativas descartadas:** Confiar únicamente en el prompt de sistema: no resiste inyección indirecta en fichas de proveedores. Registrar la pregunta completa: expondría datos comerciales en logs.
- **Costo:** Las reglas mecánicas no detectan órdenes disfrazadas con guiones ni afirmaciones sutiles sin cifras. Lo declaran `LIM-03`, `LIM-04` y `LIM-05`, con revisión semanal.

## D-05 Dos contenedores separados para API e interfaz
- **Estado:** vigente
- **Contexto:** La interfaz web mínima es solo un cliente de demostración y no debe acceder a `GEMINI_API_KEY` ni a la lógica interna de RAG o aprobaciones HITL.
- **Decisión:** `compose.yaml` levanta `api` e `interfaz` como dos servicios independientes; la interfaz solo consume `http://api:8000` por la red interna de Compose y espera a que `api` esté `healthy`.
- **Alternativas descartadas:** Un único contenedor con ambos componentes: la interfaz heredaría las variables secretas. Un HTML estático servido desde la API: no ejercitaría la red entre servicios.
- **Costo:** Dos Dockerfiles que mantener y un tiempo de arranque mayor por el healthcheck dependiente.

## D-06 Documentación de API generada y verificada automáticamente
- **Estado:** vigente
- **Contexto:** Una referencia de endpoints escrita a mano se desactualiza cada vez que cambia un esquema, un mensaje de error o una ruta.
- **Decisión:** `docs/api.md` se genera ejecutando `ejemplos_api.py` contra la aplicación real con `generar_api_md.py`, y `generar_api_md.py --comprobar` falla si el archivo queda desfasado.
- **Alternativas descartadas:** Mantener la documentación en Markdown a mano: genera desfases invisibles. Depender solo de `/docs`: no incluye ejemplos ejecutados de errores ni contexto del dominio.
- **Costo:** Cada endpoint nuevo exige agregar al menos un ejemplo en `ejemplos_api.py`, y las tablas auxiliares (`/salud`, pedidos simulados) se mantienen en código.
