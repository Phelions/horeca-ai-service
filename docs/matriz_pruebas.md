# Matriz de Pruebas

Fecha: 2026-12-07
Huella de la matriz: 5bd1cada6054
Escenarios: 6 de 6 cumplidos

| ID | Tipo | Escenario | Peticion | Esperado | Cubre | Resultado | Hallazgo |
|---|---|---|---|---|---|---|---|
| MP-01 | valido | mayusculas y espacios sobrantes en consulta | `POST /consulta {"pregunta": "  REINTENTOS ANTE TIMEOUTERR...` | 200; contiene '3 veces'; fuentes ['cliente.py'] | RF-01, RF-02, RF-03, CA-01 | PASA |  |
| MP-02 | valido | solicitud de aprobacion humana queda pendiente | `POST /aprobaciones {"orden_id": "OC-3001", "proveedor": "...` | 200; contiene 'pendiente_aprobacion' | RF-04, CA-06 | PASA |  |
| MP-03 | invalido | cuerpo sin el campo obligatorio pregunta | `POST /consulta {}` | 422; contiene 'pregunta' | RF-01 | PASA |  |
| MP-04 | invalido | pregunta hecha solo de espacios | `POST /consulta {"pregunta": "     "}` | 422; contiene 'entrada_invalida' | RF-01 | PASA |  |
| MP-05 | borde | 501 caracteres, uno sobre el limite maximo | `POST /consulta {"pregunta": "aaaaaaaaaaaaaaaaaaaaaaaaaaaa...` | 422; contiene '500' | RF-01 | PASA |  |
| MP-06 | borde | pedido bien escrito que no existe | `GET /pedidos/PED-9999` | 404; contiene 'no_encontrado' | RF-05 | PASA |  |
