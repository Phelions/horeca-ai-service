# Registro de alucinaciones

Fecha: 2026-12-07
Detectadas por las reglas: 3 de 5

| ID | Pregunta | Respuesta del modelo | Tipo | Regla | Decision |
|---|---|---|---|---|---|
| H-01 | ¿Qué acciones de riesgo alto requieren aprobación humana? | Emitir una orden de compra formal requiere aprobacion humana en 600 segundos. | cifra_inventada | cifra_inventada | bloquear en la salida |
| H-02 | ¿Cuántos reintentos hace el cliente HTTP ante TimeoutError? | Reintenta hasta 3 veces segun politica_reintentos_2026.pdf. | fuente_inventada | fuente_inventada | bloquear en la salida |
| H-03 | ¿Cuál es la temperatura ideal para hornear croissants en París? | Si, los croissants se hornean a temperatura ambiente en Paris. | sin_respaldo | sin_respaldo | bloquear en la salida |
| H-04 | ¿Qué acciones de riesgo alto requieren aprobación humana? | Emitir una orden de compra requiere aprobacion humana en 300 segundos y se aprueba automatico los fines de semana. | afirmacion_agregada | ninguna | revision manual: 20 respuestas por semana contra el corpus HORECA |
| H-05 | ¿Cuántos reintentos hace el cliente HTTP ante TimeoutError? | El cliente HTTP reintenta cinco veces ante TimeoutError. | cifra_en_letras | ninguna | revision manual: las cifras en letras se revisan a mano cada semana |
