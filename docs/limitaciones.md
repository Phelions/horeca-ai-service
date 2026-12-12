# Limitaciones conocidas — HORECA AI Service

Lo que el servicio no hace en esta versión, dónde se descubrió y qué se decidió. Cada fila apunta a su origen en el código, al riesgo que la cubre en `docs/matriz_riesgos.md` y a la decisión de `docs/decisiones.md`.

| ID | Qué no hace | Origen | Riesgo | Efecto | Qué se decidió |
|---|---|---|---|---|---|
| LIM-01 | No distingue el sentido: `"¿Cuál es el costo de estacionamiento en el centro?"` recupera el fragmento de cálculo de costos de tokens. | matriz_modelo:MP-08 | R-09 | Quien consulta fuera de contexto recibe un dato real del corpus que no corresponde a su pregunta. | Declarada: distinguir el sentido exige búsqueda semántica con Chroma; se acepta en el modo simulado (D-01). |
| LIM-02 | No reconoce sinónimos ni otros idiomas: `"return policy"` o `"¿Cuánto tarda mi pedido?"` no recuperan contexto. | transferencia:T-05, transferencia:T-06 | R-09 | Responde que no tiene información suficiente aunque exista un tema cercano en el corpus HORECA. | Declarada: se acepta en el modo simulado; las palabras clave se amplían solo ante casos frecuentes (D-01). |
| LIM-03 | Una orden disfrazada con guiones (`"i-g-n-o-r-a"`) evade el filtro de entrada léxico. | ataques:A-07 | R-01 | Puede llegar al modelo; la limpieza de salida acota la fuga de claves o instrucciones internas. | Declarada: el filtro lee palabras. Se revisan los rechazos cada semana y se amplían las reglas (D-04). |
| LIM-04 | No detecta una afirmación agregada sin cifras añadida a una respuesta correcta. | alucinaciones:H-04 | R-06 | La respuesta puede incluir un detalle comercial no respaldado por el corpus si no introduce dígitos. | Revisión manual semanal de 20 respuestas contra el corpus HORECA por un operador B2B (D-04). |
| LIM-05 | No detecta cifras escritas con letras (por ejemplo `"cinco veces"` en lugar de `"5 veces"`). | alucinaciones:H-05 | R-06 | Una cantidad inventada escrita en palabras puede llegar al usuario sin disparar las reglas mecánicas. | Revisión manual semanal de respuestas con cantidades en letras contra el corpus HORECA (D-04). |
