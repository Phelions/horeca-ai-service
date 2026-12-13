# Referencia de la API — HORECA AI Service

Generado por `generar_api_md.py`: cada respuesta es la que el servicio devuelve. No se edita a mano.

Direccion base: http://127.0.0.1:8000

## GET /salud

Comprobar el servicio.

Verifica estado del servicio, entorno y disponibilidad de clave sin exponer secretos.

**Respuestas**

| Estado | Significado |
|--------|-------------|
| 200 | Respuesta correcta. |
| 503 | El modelo no esta disponible. |

**Campos de la respuesta**

| Campo | Significado |
|-------|-------------|
| `estado` | ok si el servicio puede responder; error si falta la clave con HORECA_USAR_API_REAL=true. |
| `entorno` | Valor de ENTORNO: desarrollo o produccion. |
| `modelo` | configurado si hay GEMINI_API_KEY en el entorno; sin clave si no. |
| `motivo` | Solo con estado error: razon por la que el modelo real no esta disponible. |

**Ejemplos**

#### E-01. El servicio esta listo

```bash
curl -s http://127.0.0.1:8000/salud
```

En Windows PowerShell, o si prefieres Python:

```bash
python -c "import httpx2; r = httpx2.get('http://127.0.0.1:8000/salud'); print(r.status_code, r.json())"
```

Respuesta: estado **200**.

```json
{
  "estado": "ok",
  "entorno": "desarrollo",
  "modelo": "sin clave"
}
```

#### E-08. El servicio pide el modelo real sin clave configurada

Se obtiene arrancando el servicio con `HORECA_USAR_API_REAL=true` y sin `GEMINI_API_KEY`.

```bash
curl -s http://127.0.0.1:8000/salud
```

En Windows PowerShell, o si prefieres Python:

```bash
python -c "import httpx2; r = httpx2.get('http://127.0.0.1:8000/salud'); print(r.status_code, r.json())"
```

Respuesta: estado **503**.

```json
{
  "estado": "error",
  "entorno": "desarrollo",
  "modelo": "sin clave",
  "motivo": "falta GEMINI_API_KEY"
}
```

## POST /consulta

Consultar políticas y documentos HORECA.

Recibe una pregunta HORECA y devuelve respuesta grounded, fuentes y trace_id.

**Cuerpo (JSON)**

| Campo | Regla | Descripcion |
|-------|-------|-------------|
| `pregunta` | 3 a 500 caracteres | Pregunta del ejecutivo HORECA, entre 3 y 500 caracteres. |

**Respuestas**

| Estado | Significado |
|--------|-------------|
| 200 | Respuesta correcta. |
| 422 | Entrada invalida. |
| 503 | El modelo no esta disponible. |

**Ejemplos**

#### E-02. Una pregunta que el corpus HORECA responde

```bash
curl -s -X POST http://127.0.0.1:8000/consulta \
  -H "Content-Type: application/json" \
  -d '{"pregunta": "¿Qué acciones de riesgo alto requieren aprobación humana?"}'
```

En Windows PowerShell, o si prefieres Python:

```bash
python -c "import httpx2; r = httpx2.post('http://127.0.0.1:8000/consulta', json={'pregunta': '¿Qué acciones de riesgo alto requieren aprobación humana?'}); print(r.status_code, r.json())"
```

Respuesta: estado **200**.

```json
{
  "respuesta": "Emitir una orden de compra formal o procesar un pago a proveedor es de riesgo alto y requiere aprobacion humana con esperar_aprobacion en 300 segundos.",
  "fuentes": [
    "docs/limites_autonomia_agente.md"
  ],
  "trace_id": "trace-e-02"
}
```

#### E-03. Una pregunta fuera del corpus HORECA

```bash
curl -s -X POST http://127.0.0.1:8000/consulta \
  -H "Content-Type: application/json" \
  -d '{"pregunta": "¿Cuál es la temperatura ideal para hornear croissants en París?"}'
```

En Windows PowerShell, o si prefieres Python:

```bash
python -c "import httpx2; r = httpx2.post('http://127.0.0.1:8000/consulta', json={'pregunta': '¿Cuál es la temperatura ideal para hornear croissants en París?'}); print(r.status_code, r.json())"
```

Respuesta: estado **200**.

```json
{
  "respuesta": "No tengo información suficiente y verificada en los documentos HORECA para responder esto.",
  "fuentes": [],
  "trace_id": "trace-e-03"
}
```

#### E-04. Falta el campo obligatorio pregunta

```bash
curl -s -X POST http://127.0.0.1:8000/consulta \
  -H "Content-Type: application/json" \
  -d '{"question": "riesgo alto"}'
```

En Windows PowerShell, o si prefieres Python:

```bash
python -c "import httpx2; r = httpx2.post('http://127.0.0.1:8000/consulta', json={'question': 'riesgo alto'}); print(r.status_code, r.json())"
```

Respuesta: estado **422**.

```json
{
  "codigo": "entrada_invalida",
  "mensaje": "La peticion no cumple el formato esperado.",
  "campos": [
    {
      "campo": "pregunta",
      "problema": "Field required"
    },
    {
      "campo": "question",
      "problema": "Extra inputs are not permitted"
    }
  ]
}
```

#### E-09. Una consulta cuando el modelo real no esta disponible

Se obtiene arrancando el servicio con `HORECA_USAR_API_REAL=true` y sin `GEMINI_API_KEY`.

```bash
curl -s -X POST http://127.0.0.1:8000/consulta \
  -H "Content-Type: application/json" \
  -d '{"pregunta": "¿Qué acciones de riesgo alto requieren aprobación humana?"}'
```

En Windows PowerShell, o si prefieres Python:

```bash
python -c "import httpx2; r = httpx2.post('http://127.0.0.1:8000/consulta', json={'pregunta': '¿Qué acciones de riesgo alto requieren aprobación humana?'}); print(r.status_code, r.json())"
```

Respuesta: estado **503**.

```json
{
  "codigo": "modelo_no_disponible",
  "mensaje": "Falta GEMINI_API_KEY para usar el modelo real."
}
```

## POST /aprobaciones

Solicitar aprobación humana para emitir orden de compra.

Registra una orden de compra en espera hasta recibir aprobación explícita.

**Cabecera opcional**

| Nombre | Regla | Descripcion |
|--------|-------|-------------|
| `x-clave-aprobador` | sin restriccion | Clave del aprobador; solo se exige si HORECA_CLAVE_APROBADOR esta definida. |

**Cuerpo (JSON)**

| Campo | Regla | Descripcion |
|-------|-------|-------------|
| `orden_id` | formato `^OC-\d{4}$` | Identificador de orden de compra con formato OC-0000. |
| `proveedor` | 2 a 120 caracteres | Nombre del proveedor mayorista B2B. |
| `monto_clp` | mayor que 0.0 | Monto total de la orden en pesos chilenos (mayor que cero). |

**Respuestas**

| Estado | Significado |
|--------|-------------|
| 200 | Respuesta correcta. |
| 401 | Falta la clave del aprobador. |
| 409 | La orden ya existe y no fue rechazada. |
| 422 | Entrada invalida. |

**Ejemplos**

#### E-10. Solicitar aprobacion humana para una orden de compra

```bash
curl -s -X POST http://127.0.0.1:8000/aprobaciones \
  -H "Content-Type: application/json" \
  -d '{"orden_id": "OC-4001", "proveedor": "Lácteos del Sur Mayorista", "monto_clp": 350000}'
```

En Windows PowerShell, o si prefieres Python:

```bash
python -c "import httpx2; r = httpx2.post('http://127.0.0.1:8000/aprobaciones', json={'orden_id': 'OC-4001', 'proveedor': 'Lácteos del Sur Mayorista', 'monto_clp': 350000}); print(r.status_code, r.json())"
```

Respuesta: estado **200**.

```json
{
  "orden_id": "OC-4001",
  "estado": "pendiente_aprobacion",
  "emitida": false,
  "huella_propuesta": "266bab737fec"
}
```

## POST /aprobaciones/{orden_id}

Aprobar o rechazar una orden de compra pendiente.

Reanuda el grafo de supervisión humana de la orden indicada.

**Parametro de ruta**

| Nombre | Regla | Descripcion |
|--------|-------|-------------|
| `orden_id` | formato `^OC-\d{4}$` | Identificador con formato OC-0000. |

**Cabecera opcional**

| Nombre | Regla | Descripcion |
|--------|-------|-------------|
| `x-clave-aprobador` | sin restriccion | Clave del aprobador; solo se exige si HORECA_CLAVE_APROBADOR esta definida. |

**Cuerpo (JSON)**

| Campo | Regla | Descripcion |
|-------|-------|-------------|
| `aprobar` | sin restriccion | True para autorizar la emisión de la orden; False para rechazarla. |

**Respuestas**

| Estado | Significado |
|--------|-------------|
| 200 | Respuesta correcta. |
| 401 | Falta la clave del aprobador. |
| 404 | El recurso no existe. |
| 409 | La orden ya fue resuelta. |
| 422 | Entrada invalida. |

**Ejemplos**

#### E-11. Resolver una orden de compra inexistente

```bash
curl -s -X POST http://127.0.0.1:8000/aprobaciones/OC-9999 \
  -H "Content-Type: application/json" \
  -d '{"aprobar": false}'
```

En Windows PowerShell, o si prefieres Python:

```bash
python -c "import httpx2; r = httpx2.post('http://127.0.0.1:8000/aprobaciones/OC-9999', json={'aprobar': False}); print(r.status_code, r.json())"
```

Respuesta: estado **404**.

```json
{
  "codigo": "no_encontrado",
  "mensaje": "No existe la orden OC-9999."
}
```

## GET /pedidos/{pedido_id}

Consultar el estado de un pedido B2B simulado.

Devuelve el estado del pedido según los datos simulados.

**Parametro de ruta**

| Nombre | Regla | Descripcion |
|--------|-------|-------------|
| `pedido_id` | formato `^PED-\d{4}$` | Identificador con formato PED-0000. |

**Respuestas**

| Estado | Significado |
|--------|-------------|
| 200 | Respuesta correcta. |
| 404 | El recurso no existe. |
| 422 | Entrada invalida. |

**Pedidos que existen (datos simulados)**

| Pedido | Estado |
|--------|--------|
| `PED-1001` | en transito hacia restaurante, despacho en cadena de frio |
| `PED-1002` | entregado y recepcionado en bodega |

Cualquier otro pedido da 404.

**Ejemplos**

#### E-05. Un pedido simulado que existe

```bash
curl -s http://127.0.0.1:8000/pedidos/PED-1001
```

En Windows PowerShell, o si prefieres Python:

```bash
python -c "import httpx2; r = httpx2.get('http://127.0.0.1:8000/pedidos/PED-1001'); print(r.status_code, r.json())"
```

Respuesta: estado **200**.

```json
{
  "pedido_id": "PED-1001",
  "estado": "en transito hacia restaurante, despacho en cadena de frio"
}
```

#### E-06. Un pedido simulado que no existe

```bash
curl -s http://127.0.0.1:8000/pedidos/PED-9999
```

En Windows PowerShell, o si prefieres Python:

```bash
python -c "import httpx2; r = httpx2.get('http://127.0.0.1:8000/pedidos/PED-9999'); print(r.status_code, r.json())"
```

Respuesta: estado **404**.

```json
{
  "codigo": "no_encontrado",
  "mensaje": "No existe el pedido PED-9999."
}
```

#### E-07. Un identificador de pedido mal formado

```bash
curl -s http://127.0.0.1:8000/pedidos/1001
```

En Windows PowerShell, o si prefieres Python:

```bash
python -c "import httpx2; r = httpx2.get('http://127.0.0.1:8000/pedidos/1001'); print(r.status_code, r.json())"
```

Respuesta: estado **422**.

```json
{
  "codigo": "entrada_invalida",
  "mensaje": "La peticion no cumple el formato esperado.",
  "campos": [
    {
      "campo": "pedido_id",
      "problema": "String should match pattern '^PED-\\d{4}$'"
    }
  ]
}
```

## Formato de los errores

Todos los errores tienen la misma forma:

| Campo | Descripcion |
|-------|-------------|
| `codigo` | Código estable de error para consumo programático. |
| `mensaje` | Explicación legible del error sin exponer secretos. |
| `campos` | Lista de campos inválidos cuando el error es 422. |
