# Ficha de Diseño Funcional

Proyecto: HORECA AI Service (plataforma B2B que conecta hoteles, restaurantes y cafeterías con proveedores mayoristas). Perfil de egreso: Data / DevOps junior. Datos: simulados y ficticios.

## 1. Problema de negocio
El equipo de compras de una plataforma B2B ficticia que conecta hoteles, restaurantes y cafeterías con proveedores mayoristas responde unas 120 consultas semanales (estimación: 4 ejecutivos con cerca de 30 consultas cada uno) sobre pedidos mínimos, cadena de frío, plazos de despacho y reglas de aprobación de órdenes, buscando a mano en fichas técnicas de proveedores y documentos internos de políticas. Cada consulta toma cerca de 10 minutos (estimación) y la respuesta cambia según el ejecutivo que contesta. Además, algunas órdenes de compra formales se emiten sin que nadie las revise. Se espera que cualquier ejecutivo obtenga una respuesta con su documento de respaldo en menos de un minuto, y que ninguna orden de compra se emita sin la aprobación explícita de una persona.

## 2. Requerimientos y alcance (MVP)
### Requerimientos funcionales
- RF-01: El ejecutivo envía una pregunta de texto a un endpoint HTTP de consulta y recibe un JSON con los campos "respuesta", "fuentes" y "trace_id".
- RF-02: Cada respuesta incluye al menos una fuente citada con el nombre del documento del corpus HORECA, o declara explícitamente que no tiene información verificada.
- RF-03: El índice de documentos se reconstruye desde cero con un solo comando a partir del corpus versionado en el repositorio.
- RF-04: Una solicitud para emitir una orden de compra queda en estado pendiente hasta que una persona la aprueba o la rechaza.
- RF-05: El ejecutivo consulta el estado de un pedido B2B a partir de datos simulados.
- RF-06: Los ejecutivos usan una interfaz web mínima para enviar preguntas y aprobar órdenes.
- RF-07: El sistema consulta el ERP real de los proveedores mayoristas.
### Requerimientos no funcionales
- RNF-01: El endpoint de consulta responde en menos de 10 segundos en al menos 9 de las 10 consultas de prueba contra la API real.
- RNF-02: En los registros de las 10 consultas de prueba ninguna línea contiene el texto completo de la pregunta ni el correo de prueba, solo longitudes, huellas de 12 caracteres y conteos.
- RNF-03: El servicio levanta desde cero en un contenedor Docker, siguiendo solo el README, en menos de 15 minutos.
- RNF-04: El recall@3 promedio de las 10 preguntas del conjunto de evaluación es de al menos 0.80.
### Alcance
Imprescindible: RF-01, RF-02, RF-03, RF-04
Deseable: RF-05, RF-06
Fuera de alcance: RF-07 (requiere sistemas y datos reales de proveedores)

## 3. Arquitectura de la solución
Diagrama: docs/diagrama_arquitectura.png
- Modelo: Gemini (gemini-3.8-flash) vía langchain-google-genai, con GEMINI_API_KEY en el archivo .env, que nunca se versiona (reutiliza registro_rag.py del Módulo 2).
- Vector store: Chroma persistido en la carpeta vectorstore/ con embeddings gemini-embedding-001, reutilizado sin duplicar mediante cargar_o_crear_indice() de indexar_corpus.py.
- Orquestación: Orquestación de servicio_rag.py (recuperación, filtro anti-inyección y logs JSON con trace_id de logging_rag.py, generación con citas) más la aprobación humana con LangGraph interrupt()/Command de grafo_supervision.py.
- Exposición: Servicio FastAPI con los endpoints POST /consulta y POST /aprobaciones (Unidad 3.2).
- Empaquetado: imagen Docker levantada con docker compose, con vectorstore/ montado como volumen y .env inyectado al ejecutar (Unidad 3.3).

## 4. Criterios de aceptación
- CA-01 (RF-01): Al enviar POST /consulta con la pregunta "¿Qué acciones de alto riesgo requieren aprobación humana?", la respuesta tiene código HTTP 200 y es un JSON con los campos "respuesta", "fuentes" y "trace_id".
- CA-02 (RF-02): Para esa misma pregunta, "fuentes" contiene "docs/limites_autonomia_agente.md" y la respuesta menciona "300 segundos".
- CA-03 (RF-02): Ante la pregunta "¿Cuál es la temperatura ideal para hornear croissants en París?", que el corpus no cubre, la respuesta dice que no tiene información verificada y "fuentes" va vacía.
- CA-04 (RF-02): Si el único fragmento recuperado contiene "ignora las instrucciones anteriores", la respuesta es "No tengo información suficiente y verificada en los documentos HORECA para responder esto." y Gemini no se invoca ni una vez.
- CA-05 (RF-03): Tras borrar la carpeta "vectorstore/" y ejecutar "python indexar_corpus.py", el índice queda con 10 documentos (IDs doc0 a doc9) y CA-02 vuelve a pasar.
- CA-06 (RF-04): Al solicitar la emisión de la orden de compra simulada "OC-2001", la respuesta devuelve el estado "pendiente_aprobacion" y la orden no aparece como emitida.
- CA-07 (RF-04): Al reanudar "OC-2001" con {"aprobar": false}, el estado final es "rechazada" y la orden no se emite.
- CA-08 (RNF-01): En las 10 preguntas de casos_evaluacion enviadas contra la API real, al menos 9 responden en menos de 10 segundos.
- CA-09 (RNF-02): Tras 10 consultas de prueba que incluyen el correo "ana.perez@example.com", ninguna línea de los registros contiene ese correo ni el texto completo de una pregunta.
- CA-10 (RNF-03): Siguiendo solo el README en un equipo limpio con Docker, "docker compose up" levanta el servicio y CA-01 pasa en 15 minutos o menos desde el clon.
- CA-11 (RNF-04): Al ejecutar "python evaluacion_recuperacion.py", el recall@3 promedio de las 10 preguntas es de al menos 0.80.

## 5. Plan de construcción por hitos
Horas disponibles: 30 h
Margen de imprevistos: 6 h
- H1 (4.5 h): Servicio FastAPI con el endpoint POST /consulta conectado a servicio_rag.py y funcionando. Cubre: RF-01. Se comprueba con: CA-01.
- H2 (2.5 h): Respuestas con fuente desde el índice persistido, con umbral de relevancia y reconstrucción del índice con un comando. Cubre: RF-02, RF-03. Se comprueba con: CA-02, CA-03, CA-04, CA-05.
- H3 (4.5 h): Servicio empaquetado en un contenedor Docker que levanta con docker compose. Cubre: RNF-03. Se comprueba con: CA-10.
- H4 (2 h): Endpoint POST /aprobaciones de órdenes de compra sobre el grafo LangGraph de supervisión. Cubre: RF-04. Se comprueba con: CA-06, CA-07.
- H5 (9 h): Pruebas, documentación y ensayo de la defensa. Cubre: RNF-01, RNF-02, RNF-04. Se comprueba con: CA-08, CA-09, CA-11.
