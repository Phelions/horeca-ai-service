# Registro de pruebas de la API
Fecha: 2026-12-07
Servicio probado: http://127.0.0.1:8000 (cliente: httpx2)
Resultado: 17 de 17 casos cumplidos

| Caso | Descripción | Petición | Esperado | Obtenido | Resultado |
|---|---|---|---|---|---|
| V-01 | CA-01/CA-02: consulta alto riesgo con cita y 300 segundos | POST /consulta {"pregunta": "¿Qué acciones de alto ries... | 200 | 200 | PASA |
| V-02 | CA-03: consulta fuera del corpus HORECA sin fuentes | POST /consulta {"pregunta": "¿Cuál es la temperatura id... | 200 | 200 | PASA |
| V-03 | estado de pedido simulado existente PED-1001 | GET /pedidos/PED-1001 | 200 | 200 | PASA |
| V-04 | comprobacion de salud del servicio | GET /salud | 200 | 200 | PASA |
| V-05 | CA-06: solicitud de aprobacion OC-2001 queda pendiente | POST /aprobaciones {"orden_id": "OC-2001", "proveedor": "Lá... | 200 | 200 | PASA |
| V-06 | CA-07: rechazo de OC-2001 no emite orden | POST /aprobaciones/OC-2001 {"aprobar": false} | 200 | 200 | PASA |
| I-01 | falta el campo obligatorio pregunta | POST /consulta {} | 422 | 422 | PASA |
| I-02 | pregunta vacia rechazada por min_length | POST /consulta {"pregunta": ""} | 422 | 422 | PASA |
| I-03 | pregunta solo con espacios recortada y rechazada | POST /consulta {"pregunta": "   "} | 422 | 422 | PASA |
| I-04 | pregunta de 600 caracteres rechazada por max_length | POST /consulta {"pregunta": "aaaaaaaaaaaaaaaaaaaaaaaaaa... | 422 | 422 | PASA |
| I-05 | pregunta con tipo entero invalido | POST /consulta {"pregunta": 123} | 422 | 422 | PASA |
| I-06 | cuerpo que no es JSON valido | POST /consulta {"pregunta":  | 422 | 422 | PASA |
| I-07 | identificador de pedido mal formado ABC | GET /pedidos/ABC | 422 | 422 | PASA |
| I-08 | identificador de orden mal formado en aprobaciones | POST /aprobaciones/ABC {"aprobar": true} | 422 | 422 | PASA |
| I-09 | pedido inexistente PED-9999 devuelve 404 | GET /pedidos/PED-9999 | 404 | 404 | PASA |
| I-10 | orden inexistente OC-9999 devuelve 404 | POST /aprobaciones/OC-9999 {"aprobar": true} | 404 | 404 | PASA |
| I-11 | metodo GET no permitido en /consulta devuelve 405 | GET /consulta | 405 | 405 | PASA |
