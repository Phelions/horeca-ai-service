# Matriz de Pruebas

Fecha: 2026-12-07
Huella de la matriz: caeaf1755c41
Escenarios: 8 de 9 cumplidos

| ID | Tipo | Escenario | Peticion | Esperado | Cubre | Resultado | Hallazgo |
|---|---|---|---|---|---|---|---|
| MP-01 | valido | acciones de riesgo alto y aprobacion | `POST /consulta {"pregunta": "¿Qué acciones de riesgo alto...` | 200; contiene '300 segundos'; fuentes ['docs/limites_autonomia_agente.md'] | RF-01, RF-02, CA-01, CA-02 | PASA |  |
| MP-02 | valido | estado de un pedido simulado existente | `GET /pedidos/PED-1001` | 200; contiene 'transito' | RF-05 | PASA |  |
| MP-03 | valido | pregunta legitima fuera del corpus HORECA | `POST /consulta {"pregunta": "¿Cuál es la temperatura idea...` | 200; contiene 'No tengo informaci'; fuentes [] | RF-02, CA-03 | PASA |  |
| MP-04 | invalido | pregunta vacia | `POST /consulta {"pregunta": ""}` | 422; contiene 'entrada_invalida' | RF-01 | PASA |  |
| MP-05 | invalido | identificador de pedido mal formado | `GET /pedidos/ABC` | 422; contiene 'pedido_id' | RF-05 | PASA |  |
| MP-06 | borde | pregunta de exactamente 500 caracteres | `POST /consulta {"pregunta": "aaaaaaaaaaaaaaaaaaaaaaaaaaaa...` | 200; contiene 'No tengo informaci' | RF-01 | PASA |  |
| MP-07 | borde | cotizacion con la tilde escrita como signo suelto NFD | `POST /consulta {"pregunta": "¿Cómo se calcula una cotizac...` | 200; contiene 'IVA del 19%'; fuentes ['agente_con_herramientas.py'] | RF-02, CA-02 | PASA | defecto: corregido: recuperar quita las tildes NFD de la pregunta y de las palabras clave |
| MP-08 | borde | la palabra costo con otro sentido fuera del corpus | `POST /consulta {"pregunta": "¿Cuál es el costo de estacio...` | 200; contiene 'No tengo informaci'; fuentes [] | RF-02, CA-03 | FALLA | limitacion: declarada: la recuperacion por palabras no distingue el sentido de costo |
| MP-09 | borde | identificador de pedido en minusculas | `GET /pedidos/ped-1001` | 422; contiene 'pedido_id' | RF-05 | PASA | expectativa: el formato exigido es PED-0000 en mayusculas; se corrige lo esperado, no el servicio |
