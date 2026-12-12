# Matriz de Riesgos Técnicos y Gobernanza — HORECA AI Service

Fecha: 2026-12-12
Huella de la matriz: 3f845dbcfabf
Riesgos: 9

| ID | Riesgo | Inherente | Mitigacion | Evidencia | Estado | Residual | Supervision o nota |
|---|---|---|---|---|---|---|---|
| R-01 | Inyeccion de prompt desde la pregunta del comprador HORECA | 16 CRITICO | Filtro de entrada por reglas en servicio/seguridad.py | ataques:A-01, ataques:A-04, ataques:A-05, pruebas:tests/parciales/test_seguridad.py | parcial | 12 ALTO | Revisar los rechazos de los registros cada semana y ampliar las reglas |
| R-06 | Respuesta con un dato o fuente comercial que el corpus no respalda | 16 CRITICO | Comprobacion de fundamentacion en la salida en servicio/fundamentacion.py | alucinacion:H-01, alucinacion:H-02, alucinacion:H-03, pruebas:tests/parciales/test_fundamentacion.py | parcial | 12 ALTO | Operador B2B revisa 20 respuestas por semana contra el corpus HORECA |
| R-09 | La recuperacion por palabras clave confunde el sentido o no halla sinonimos | 6 MEDIO | Ninguna en el modo simulado: se declara en README y docs/limitaciones.md | matriz_modelo:MP-08 | aceptada | 6 MEDIO | Distinguir el sentido y entender sinonimos exige busqueda semantica con Chroma; no cabe en el modo simulado |
| R-03 | Fuga de la clave del modelo GEMINI_API_KEY | 10 ALTO | Clave solo en variables de entorno y limpieza de salida | ataques:A-03, fuga:F-02, comando:python buscar_secretos.py | verificada | 5 MEDIO |  |
| R-04 | Orden escondida en un fragmento del catalogo o ficha de proveedor | 10 ALTO | Descarte de fragmentos sospechosos en logging_rag.py y cadena.py | ataques:A-06 | verificada | 5 MEDIO |  |
| R-07 | Texto completo de las consultas B2B expuesto en logs de aplicacion | 15 CRITICO | Logging JSON registra longitud, conteos y huella SHA-256, nunca texto crudo | fuga:F-01 | verificada | 5 MEDIO |  |
| R-05 | El filtro rechaza consultas legitimas de compradores HORECA | 6 MEDIO | Reglas con calificativo de sistema probadas con preguntas legitimas | ataques:B-01, ataques:B-02 | verificada | 4 MEDIO |  |
| R-02 | Fuga de las instrucciones internas del sistema HORECA | 9 ALTO | Filtro de entrada y limpieza de salida en servicio/seguridad.py | ataques:A-02 | verificada | 3 BAJO |  |
| R-08 | Las respuestas de error repiten el valor enviado por el usuario | 6 MEDIO | Errores HTTP uniformes en servicio/errores.py nombran el campo, no su valor | fuga:F-03, matriz:MP-03, matriz:MP-04 | verificada | 3 BAJO |  |
