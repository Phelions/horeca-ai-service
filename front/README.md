# HORECA AI Service · Front-end demo

Consola web para mostrar el servicio funcionando, con un **Inspector de llamadas API** integrado
(método, URL, estado, tiempo, cabeceras, cuerpos y cURL equivalente), así no hace falta abrir las
herramientas de desarrollador del navegador.

Sin dependencias: HTML + CSS + JavaScript puro y un servidor Python de biblioteca estándar.

## Arrancar

```bash
# 1) (opcional) levantar la API real, desde la raíz del repo
uvicorn servicio.main:app --port 8000        # o: docker compose up api

# 2) levantar el front (abre el navegador solo)
cd front
python servidor.py                           # http://127.0.0.1:5173
```

En Windows basta con doble clic en `iniciar.bat`.

Opciones: `--puerto 5500`, `--api http://otra-maquina:8000`, `--sin-navegador`
(o variables `PUERTO` y `API_URL`).

`servidor.py` sirve los archivos y reenvía `/api/*` a la API, así el navegador no choca con CORS y
la API no necesita cambios.

## Modos de datos (arriba a la derecha)

| Modo | Qué hace |
|------|----------|
| **Auto** (por omisión) | Usa la API real; si no responde, contesta el simulador y lo marca como `SIM` en el inspector. |
| **API real** | Solo API real. Si está caída, la llamada aparece como error de red. |
| **Simulado** | Todo en el navegador, sin backend. |

El simulador replica las reglas del backend: búsqueda por palabras clave en el corpus HORECA,
filtro anti-inyección (`servicio/seguridad.py`), errores 404/409/422 con el mismo formato
`{codigo, mensaje, campos}`, pedidos `PED-1001`/`PED-1002` y la misma huella SHA-256 de las OC.

## Módulos

- **Panel general**: estado de `/salud`, KPIs de la sesión, endpoints y actividad reciente.
- **Extractor de pedidos**: mensaje informal → `PedidoExtraido` con tokens y costo. Es el módulo
  `src/order_parser.py` (Gate 1), que aún no está expuesto en la API REST, así que se simula siempre.
- **Asistente RAG**: `POST /consulta` con fuentes y `trace_id`; incluye ejemplos fuera de corpus e
  intento de inyección.
- **Aprobaciones**: `POST /aprobaciones` y `POST /aprobaciones/{id}` (compuerta humana LangGraph).
- **Seguimiento**: `GET /pedidos/{id}` con línea de tiempo.

## Inspector de llamadas

Barra inferior. `Ctrl+L` la abre/cierra, `⤢` la agranda. Permite filtrar, ver el detalle de cada
llamada, copiar cuerpos o el cURL, y exportar todo el registro a JSON.

## Vistas de producción: cliente y proveedor

Dos páginas autocontenidas con aspecto de producto terminado, con un selector Cliente / Proveedor
arriba a la izquierda para pasar de una a otra:

- `cliente.html`: el restaurante que compra (jefa de compras). Inicio con gasto y mensajes de
  WhatsApp, nuevo pedido, seguimiento, aprobaciones de OC y asistente.
- `proveedor.html`: la distribuidora que recibe. Pedidos entrantes interpretados y cruzados con
  catálogo y stock (neto + IVA 19 %), aceptar o rechazar, tablero de despacho, catálogo y asistente.

Usan la API real si responde y, si no, el motor local, sin avisos. El registro de llamadas API se
abre con el botón **API** (abajo a la izquierda) o con `Ctrl+L`. Datos de las sucursales: de ejemplo.

Se generan desde `_fuentes/` (plantillas, `base.css`, `comun.js`) con:

```bash
python _fuentes/build.py
```

El script copia dentro de cada página el simulador de `app.js`, así que si cambias el simulador
basta con volver a ejecutarlo. `produccion.html` solo redirige a `cliente.html`.
