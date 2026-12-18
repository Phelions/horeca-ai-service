# 🍳 HORECA AI Service — Procesamiento Inteligente de Pedidos Gastronómicos

[![Python Version](https://img.shields.io/badge/python-3.14-blue.svg)](https://www.python.org/)
[![Status](https://img.shields.io/badge/Gate%203-Capstone%20Aprobado%20(100%2F100)-success.svg)](docs/gate3.md)
[![License](https://img.shields.io/badge/license-MIT-green.svg)]()

> **Solución de Inteligencia Artificial Generativa para la digitalización, extracción estructurada de insumos y auditoría de costos en compras mayoristas para el sector HORECA (Hoteles, Restaurantes y Cafeterías).**

**Acceso rápido (Gate 3 / operación actual):** [Requisitos](#requisitos) · [Instalación](#instalación-para-desarrollo) · [Configuración](#configuración) · [Cómo arrancar](#cómo-arrancar) · [Pruebas](#pruebas) · [Decisiones técnicas](#decisiones-técnicas) · [Limitaciones conocidas](#limitaciones-conocidas) · [Estructura](#estructura-del-repositorio) · [Video](#-video-de-demostración-gate-3) · [Informe Gate 3 (`docs/gate3.md`)](docs/gate3.md)

## 🎬 Video de demostración (Gate 3)

[![Video de demostración del Gate 3: puesta en marcha, camino feliz, casos de borde y limitaciones](https://img.youtube.com/vi/B-Jm_x34644/hqdefault.jpg)](https://youtu.be/B-Jm_x34644)

Recorrido de 7 minutos y medio: problema y arquitectura, puesta en marcha con Docker Compose, camino feliz (consultas con fuente, pedidos, aprobación humana y Gemini real), casos de borde y limitaciones documentadas. [Ver en YouTube](https://youtu.be/B-Jm_x34644).

---

## ▶️ Inicio rápido (5 minutos)

Windows PowerShell (con Docker Desktop encendido):

```powershell
git clone https://github.com/Phelions/horeca-ai-service.git
cd horeca-ai-service
Copy-Item .env.example .env
docker compose up -d --build
docker compose ps
curl.exe http://127.0.0.1:8000/salud
start http://127.0.0.1:8080
```

Linux o macOS: los mismos pasos, con `cp .env.example .env` y abriendo `http://127.0.0.1:8080` en el navegador. Sin clave de Gemini, la aplicación funciona en modo simulado determinista; para el modo real, completa `GEMINI_API_KEY` en `.env`, pon `HORECA_USAR_API_REAL=true` y vuelve a ejecutar `docker compose up -d`.

Pruebas locales sin Docker (con el entorno virtual activo): `python -m pytest -q`.


## 📌 1. Problema de Negocio y Propuesta de Valor

En la operación diaria de cocinas y restaurantes, los pedidos de insumos se realizan típicamente a altas horas de la noche o en el cambio de turno mediante **mensajes informales de WhatsApp, audios transcritos o notas manuscritas** enviadas a proveedores y administradores. 

### Desafíos Detectados:
1. **Ambigüedad y Errores de Abastecimiento:** Expresiones coloquiales (*"mándame media caja de tomate limachino firme"*, *"2 bidones de lavaloza"*) suelen provocar despachos incorrectos o duplicados.
2. **Falta de Trazabilidad Estructurada:** Los datos no entran directamente al sistema ERP o de inventario, obligando a una transcripción manual propensa a retrasos.
3. **Sobrecostos Ocultos:** Variaciones imprevistas de precio entre el pedido informal y la factura del proveedor mayorista.

### Propuesta de HORECA AI Service:
Un cliente de IA robusto, modular y altamente tipado que transforma el texto libre en una **orden de compra normalizada en JSON bajo esquemas estrictos de Pydantic**, garantizando validación preventiva, manejo exhaustivo de contingencias de red/cuota, auditoría de tokens en vivo y cálculo del costo económico por transacción.

---

## 🏗️ 2. Arquitectura de la Miniaplicación

La miniaplicación sigue el principio de **Responsabilidad Única (SRP)** y separación estricta de capas, permitiendo su reutilización directa en los flujos de orquestación y RAG del **Gate 2**, y su empaquetado en contenedores FastAPI en el **Gate 3**.

![Diagrama de Arquitectura de la Miniaplicación](docs/diagrama_arquitectura_gate1.png)

### Componentes Principales:
* **`src/main.py`**: Punto de entrada principal ("main") ejecutable de la miniaplicación para demostración y ejecución directa del Gate 1.
* **`src/consumo_api.py`**: Módulo base con las funciones puras requeridas por la arquitectura:
  * `armar_peticion(...)`: Inyecta `systemInstruction`, payloads y configuración de `responseSchema`.
  * `enviar_peticion(...)`: Ejecuta el POST HTTP con timeout y manejo especializado de excepciones (conexión, 401, 429).
  * `extraer_texto(...)`: Navega de forma segura el árbol de respuesta JSON de Gemini.
  * `parsear_respuesta_json(...)`: Limpia bloques markdown y aísla objetos JSON con tolerancia a texto conversacional introductorio en modelos sin restricción estricta de MIME.
  * `calcular_costo(...)`: Mapea `usageMetadata` a costos en USD según las tarifas oficiales.
* **`src/order_parser.py`**: Fachada de dominio con esquemas Pydantic (`ItemPedido`, `PedidoExtraido`), validación de entradas tempranas y logging operativo.
* **`prompts/banco.py`**: Catálogo de prompts de sistema versionados con esquemas de validación estructural.
* **`prompts/test_consistencia.py`**: Suite de validación de consistencia probabilística para garantizar salidas reproducibles.
* **`docs/decision-arquitectura.md`**: Registro formal de arquitectura comparando empíricamente la familia Gemini (Octubre 2026) y fundamentando la elección de `Gemini 3.8 Flash` frente a `Gemini 3.5 Flash-Lite`, `Gemini 3.1 Pro` y `Gemini 4 Argon`.

### 📊 Benchmark Oficial de Modelos Gemini (Octubre 2026):

| Modelo Gemini | Latencia Promedio (TTFT / End-to-End) | Costo Entrada (por 1k tokens) | Costo Salida (por 1k tokens) | Costo Mensual Estimado (50k ped./mes) | Límites y Escala a 50k pedidos |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Gemini 3.5 Flash-Lite** | Muy Baja (~100-150ms / ~0.5s) | $0,00030 | $0,00250 | $92,50 USD | Excelente. Soporta la carga en Pay-Per-Token estándar sin cuellos de botella. |
| **Gemini 3.8 Flash** | **Baja (~150-250ms / ~0.8s)** | **$0,00075** | **$0,00375** | **$168,75 USD** | **Recomendado**. Modelo óptimo para flujos de trabajo autónomos y alta concurrencia. |
| **Gemini 3.1 Pro (Preview)** | Media (~400-600ms / ~2.0s) | $0,00200 | $0,01200 | $500,00 USD | Viable. Requiere controlar cuotas de RPM en Google AI Studio si los pedidos se concentran. |
| **Gemini 4 Argon** | Alta (~600-900ms / ~3.5s) | $0,00200 | $0,01000 | $450,00 USD | Alta capacidad. Lanzado este mes; ideal solo si los pedidos requieren razonamiento complejo extremo. |

---

## ⚡ 3. Instalación Rápida y Entorno Reproducible

### Prerrequisitos:
* **Python 3.14** (misma versión que usa `Dockerfile`) instalado y accesible en consola.
* **Git** configurado.
* Una API Key válida de **Google Gemini API** (Google AI Studio) solo para el modo real.
* Para despliegue con contenedores, ver la sección [Cómo arrancar](#cómo-arrancar).

### Paso 1: Clonar e Inicializar el Entorno Virtual
```bash
# Clonar el repositorio
git clone https://github.com/Phelions/horeca-ai-service.git
cd horeca-ai-service

# Crear entorno virtual aislado
python3 -m venv .venv

# Activar entorno virtual
# En Linux / macOS:
source .venv/bin/activate
# En Windows (PowerShell):
.\.venv\Scripts\Activate.ps1
```

### Paso 2: Instalar Dependencias Fijadas
```bash
pip install -r requirements-dev.txt
```

### Paso 3: Configurar Secretos y Variables de Entorno
Crea tu archivo `.env` a partir de la plantilla de referencia (los secretos nunca se suben a Git):
```bash
cp .env.example .env
```
Edita `.env` y define tu credencial:
```ini
GEMINI_API_KEY=
GEMINI_MODEL=gemini-3.8-flash
LOG_LEVEL=INFO
```

---

## 🚀 4. Modo de Uso y Ejemplos de Ejecución

### Ejecución de la Miniaplicación:
```bash
# Opción 1: Punto de entrada raíz (Estándar de evaluación Gate 1):
python main.py

# Opción 2: Punto de entrada dentro de src/:
python src/main.py

# Opción 3: Ejecución directa del módulo de dominio:
python src/order_parser.py
```

### Ejemplo de Entrada (Mensaje Informal de Cocina):
```text
"Hola don Carlos, para mañana necesitamos con urgencia 2 cajas de tomate limachino 
bien firme, 3 sacos de harina panadera, unos 10 kilos de posta negra limpia 
y 2 bidones de lavaloza concentrado. Ah y si tiene palta hass, mándeme 1 caja. Gracias!"
```

### Ejemplo de Salida Normalizada (JSON):
```json
{
  "status": "success",
  "pedido": {
    "items": [
      {
        "producto_mencionado": "tomate limachino",
        "cantidad": 2.0,
        "unidad_mencionada": "caja",
        "observaciones": "bien firme"
      },
      {
        "producto_mencionado": "harina panadera",
        "cantidad": 3.0,
        "unidad_mencionada": "saco",
        "observaciones": null
      },
      {
        "producto_mencionado": "posta negra",
        "cantidad": 10.0,
        "unidad_mencionada": "kilo",
        "observaciones": "limpia"
      },
      {
        "producto_mencionado": "lavaloza concentrado",
        "cantidad": 2.0,
        "unidad_mencionada": "bidon",
        "observaciones": null
      },
      {
        "producto_mencionado": "palta hass",
        "cantidad": 1.0,
        "unidad_mencionada": "caja",
        "observaciones": "si tiene disponible"
      }
    ]
  },
  "token_metrics": {
    "prompt_tokens": 348,
    "candidates_tokens": 126,
    "total_tokens": 474,
    "costo_entrada_usd": 0.00002610,
    "costo_salida_usd": 0.00003780,
    "costo_total_usd": 0.00006390
  },
  "model_used": "gemini-3.8-flash"
}
```

### ⚠️ Limitaciones del Alcance (Qué hace y qué NO hace la app - Gate 1):

* **Qué SÍ hace la miniaplicación:**
  * ✅ Procesa texto libre informal gastronómico y extrae ítems estructurados con esquemas Pydantic (`ItemPedido`, `PedidoExtraido`).
  * ✅ Realiza validación preventiva temprana rechazando cadenas vacías o tipos inválidos antes de invocar la API.
  * ✅ Maneja resiliencia ante contingencias externas (caídas de red, cuotas 429 y credenciales 401).
  * ✅ Audita el consumo exacto de tokens y calcula el costo operacional en USD en vivo según tarifas de Gemini 3.8 Flash.
* **Qué NO hace la miniaplicación (Delimitación para Gates 2 y 3):**
  * ❌ No implementa autenticación de usuarios finales ni sesiones HTTP (fuera del alcance del MVP; el **Gate 3** expone la API REST FastAPI para demostración sin autenticación de usuario final).
  * ❌ No realiza búsqueda semántica contra bases vectoriales locales ni emparejamiento con catálogos (reservado para ChromaDB y RAG en **Gate 2**).
  * ❌ No persiste datos en bases relacionales SQL ni emite órdenes de pago financiero directo.
  * ❌ Requiere conectividad a internet para autenticarse contra el endpoint oficial de Google Gemini API.

---

## 🛡️ 5. Manejo de Errores y Criterios Críticos

El cliente está blindado para **no fallar silenciosamente** y proporcionar mensajes accionables:

| Escenario de Falla | Mecanismo de Control | Respuesta del Sistema |
| :--- | :--- | :--- |
| **Entrada vacía o nula** | Validación preventiva (`validar_entrada`) | Lanza `ValueError: El texto del pedido no puede estar vacío...` antes de consumir API. |
| **Caída de red / DNS** | `try / except requests.exceptions.ConnectionError` | Lanza `RuntimeError: Error de red: No se pudo conectar con el servicio...` |
| **API Key inválida** | Detección de código HTTP 401 | Lanza `PermissionError: Error de autenticación (401)...` |
| **Límite de cuota excedido** | Detección de código HTTP 429 | Lanza `RuntimeError: Cuota excedida (429)...` |
| **Markdown o JSON corrupto** | Limpieza con Regex (`re.sub`) + `try/except json.JSONDecodeError` | Lanza `ValueError: La respuesta generada no pudo interpretarse como JSON...` |

---

## 🗂️ 6. Banco de Prompts y Consistencia (U1.5)

El directorio `prompts/` contiene el banco de prompts versionados y el script de verificación estadística:

1. **`extraer_pedido_horeca`**: Extracción quirúrgica de productos, cantidades y unidades.
2. **`clasificar_urgencia_pedido`**: Clasificación de criticidad horaria para logística de despacho.
3. **`resumen_orden_compra`**: Síntesis ejecutiva de insumos con alertas de frío y perecibilidad.

### Ejecutar la Prueba de Consistencia:
```bash
python prompts/test_consistencia.py
```
El script ejecuta cada prompt 3 veces consecutivas contra la API real y persiste las métricas en `prompts/registro_resultados.json` demostrando una **tasa de consistencia del 100%**.

---

## 🧪 7. Suite de Pruebas Automatizadas

Se implementó una suite con **pytest** que cubre casos de prueba válidos, inválidos y casos de borde:

```bash
pytest tests/ -v
```

### Casos Cubiertos:
* ✅ Validación de cadenas vacías y tipos erróneos.
* ✅ Cálculo matemático exacto de tokens y costos en USD.
* ✅ Limpieza de delimitadores markdown en salidas JSON.
* ✅ Conformidad y tipado de esquemas Pydantic (`ItemPedido`, `PedidoExtraido`).
* ✅ Manejo simulado de fallos de red (`ConnectionError`), cuota (`429`) y autenticación (`401`).

---

## ⛓️ 7.1. LangChain y Orquestación de Flujos (U2.3)

Como parte de la evolución hacia arquitecturas generativas modulares y resilientes en el Módulo 2 (Bloques 18, 19 y 20), se incorporó la orquestación avanzada con **LangChain Expression Language (LCEL)**:

1. **Chain Secuencial de Tres Pasos (`cadena_tres_pasos.py` / Bloque 18):**
   * Encadenamiento fluido con el operador `|` compuesto por:
     * `plantilla_extraccion`: Aislamiento de puntos centrales del texto.
     * `plantilla_simplificacion`: Reformulación a lenguaje directo sin jerga.
     * `plantilla_formato`: Estructuración final en viñetas markdown.
   * `StrOutputParser` e intermediarios funcionales para evitar fuga de metadatos o descalces de tipos.
   * Ejecución desacoplada e inyección de modelos (`tests/test_cadena_tres_pasos.py`).

2. **Enrutamiento Condicional según la Entrada (`enrutamiento.py` / Bloque 19):**
   * Clasificador temprano normalizado (`strip().lower()`) para discriminar intenciones (`queja`, `sugerencia`, `pregunta`).
   * `RunnablePassthrough.assign(categoria=...)` que conserva intacto el payload de entrada.
   * Bifurcación condicional mediante `RunnableBranch` con ruta de respaldo por defecto ante clasificaciones no contempladas (`tests/test_enrutamiento.py`).

3. **Flujo Orquestado End-to-End y Resiliencia (`orquestacion.py` / Bloque 20):**
   * Integración directa al dominio HORECA: pedidos gastronómicos, reclamos de facturas y consultas de precios.
   * Manejo granular de contingencias mediante `.with_fallbacks([paso_respaldo])` para que una caída de API o timeout en un paso intermedio no tumbe la transacción (`tests/test_orquestacion.py`).
   * Documentación formal del checklist de diseño en [`docs/checklist_orquestacion.md`](docs/checklist_orquestacion.md).

```bash
# Ejecutar la suite completa de orquestación LCEL
pytest tests/test_cadena_tres_pasos.py tests/test_enrutamiento.py tests/test_orquestacion.py -v
```

---

## 🤖 7.2. Agente Inteligente con Herramientas, HITL y Memoria Conversacional (U2.4)

En el marco de la Unidad 2.4 (Bloques 21, 22 y 23 / Actividad Core), se diseñó e implementó un agente conversacional robusto para el dominio HORECA (`agente_con_herramientas.py`) utilizando `langchain-classic` (`create_tool_calling_agent`, `AgentExecutor(return_intermediate_steps=True)`) y `ChatGoogleGenerativeAI(model="gemini-3.8-flash")`:

1. **Herramientas de Dominio en Tres Niveles de Riesgo:**
   * **Riesgo Bajo (Solo lectura / Cálculo):** `consultar_catalogo_insumos` y `calcular_cotizacion`. Tipado estricto con `EsquemaCalcularCotizacion` (`BaseModel`), cálculo de subtotales e IVA (19%) sin efectos secundarios.
   * **Riesgo Medio (Escritura reversible):** `crear_borrador_pedido` y `cancelar_borrador_pedido`. Permiten emitir órdenes en estado `BORRADOR` o anularlas sin compromisos contractuales ni financieros.
   * **Riesgo Alto (Escritura irreversible / Impacto financiero):** `emitir_orden_compra_formal` y `procesar_pago_proveedor`. Emisión de órdenes vinculantes y pagos bancarios con control estricto de autonomía humana.

2. **Control de Autonomía Humana (Human-In-The-Loop / HITL):**
   * Función `esperar_aprobacion(mensaje, tiempo_limite_segundos=300)` sobre `sys.stdin` con `select.select()`, implementando política de falla segura (*fail-closed*) ante timeouts o rechazos.
   * Invocación exclusiva dentro de las herramientas de riesgo alto (`grep -n "esperar_aprobacion(" agente_con_herramientas.py` coincide únicamente con su definición y las 2 herramientas de alto riesgo).
   * Persistencia de autorizaciones en `evidencias/registro_aprobaciones.jsonl` mediante `registrar_aprobacion`.

3. **Memoria Conversacional Multiturno Aislada:**
   * `RunnableWithMessageHistory` con `InMemoryChatMessageHistory` indexada por `session_id`, evitando fuga de contexto entre negocios compradores o usuarios distintos.
   * Estructura estricta de placeholders en `ChatPromptTemplate`:
     1. `("system", PROMPT_SISTEMA_HORECA)`
     2. `MessagesPlaceholder("chat_history")`
     3. `("human", "{entrada}")`
     4. `MessagesPlaceholder("agent_scratchpad")`

4. **Auditoría Forense de Trazas y Detección de Anomalías:**
   * Volcado atómico en UTF-8 JSON Lines de cada acción y observación en `evidencias/trazas_agente.jsonl` mediante `registrar_traza`.
   * Analizador automatizado `marcar_repeticiones_sospechosas` para identificar bucles infinitos o invocaciones consecutivas anómalas (`herramientas[i] == herramientas[i - 1]`).
   * Documento oficial de límites de autonomía en [`docs/limites_autonomia_agente.md`](docs/limites_autonomia_agente.md).

```bash
# Ejecutar la suite completa del agente con herramientas y autonomía
pytest tests/test_agente_con_herramientas.py -v

# Ejecución interactiva del agente para generar trazas reales en vivo
python agente_con_herramientas.py
```

---

## 🔎 7.3. Flujo RAG con Chroma, Evaluación de Recuperación y Auditoría de Latencia/Costo (U2.5)

En el marco de la Unidad 2.5 (Bloques 24, 25, 26, 27 y 28 / Actividad Core), se implementó el flujo RAG completo sobre documentación técnica de la plataforma B2B HORECA con `langchain-chroma`, `GoogleGenerativeAIEmbeddings` (models/gemini-embedding-001) y `ChatGoogleGenerativeAI` (`gemini-3.8-flash`):

1. **Chunking, Metadata e Indexación Persistente (`tests/test_chunking.py`, `indexar_corpus.py`):**
   * Comparación empírica entre `CharacterTextSplitter` y `RecursiveCharacterTextSplitter` (`tests/test_chunking.py`).
   * Indexación de 10 documentos técnicos HORECA (`doc0` a `doc9`, cada uno con metadata `"fuente"` e IDs explícitos) usando `chunk_size=200`, `chunk_overlap=30`, validación de integridad, reintentos ante errores `429` y persistencia en `vectorstore/` (excluida en `.gitignore`).

2. **Recuperación Semántica y Prompt Dinámico con Citas (`recuperacion.py`):**
   * Reconexión al índice Chroma persistido mediante `cargar_vectorstore()`, formateo numerado `[N]` del contexto recuperado y mapa `citas` (`{1: fuente, ...}`), instruyendo explícitamente a citar fuentes o admitir insuficiencia de contexto.

3. **Evaluación Cuantitativa de Recuperación (`evaluacion_recuperacion.py`, `evidencias/resultados_evaluacion.txt`):**
   * Evaluación con `precision_at_k`, `recall_at_k` y `f1` sobre 10 preguntas etiquetadas (`K=3`), logrando promedio real `precision: 0.333` y `recall: 1.000`.

4. **Preflight, Latencia y Costo Real (`preflight.py`, `registro_rag.py`, `leer_registros.py`, `docs/checklist_rag.md`):**
   * Chequeo previo local (`preflight.py`) validando `vectorstore/` y `.gitignore`.
   * Instrumentación por etapa (`embed_y_busqueda` vs `generacion`) con `time.perf_counter()` y conteo real de tokens (`usage_metadata`) en `evidencias/registros_latencia_costo.jsonl`, contrastando `k=3` vs `k=6`.
   * Revisión formal en [`docs/checklist_rag.md`](docs/checklist_rag.md) y pruebas offline en `tests/test_rag_u25.py`.

```bash
# 1. Indexar corpus en vectorstore/ y verificar preflight
python indexar_corpus.py
python preflight.py

# 2. Probar recuperación con citas y evaluación cuantitativa
python recuperacion.py
python evaluacion_recuperacion.py

# 3. Registrar latencia/costo real y leer resumen
python registro_rag.py
python leer_registros.py

# 4. Ejecutar pruebas automatizadas offline de U2.5
python -m pytest tests/test_chunking.py tests/test_rag_u25.py -v
```

---

## 🧩 7.4. Personalización de Modelos y Decisión Fundamentada (U2.6)

En el marco de la Unidad 2.6 (Bloques 29 y 30 / Actividad Core), se exploró cuándo usar RAG, fine-tuning completo, PEFT y soft-prompting y se formalizó la estrategia para HORECA AI Service:

1. **Verificación de entorno y tipos de tuning (`verificar_entorno.py`):**
   * Valida `google-genai` (`3.2.0`), `GEMINI_API_KEY`, modos `TuningMode`, tamaños de adapter `AdapterSize` y campos de `CreateTuningJobConfig`, además de `explicar_error`.

2. **Laboratorio guiado de dataset PEFT (`dataset_tuning.py` / Bloque 29):**
   * Dataset propio del dominio B2B HORECA con **12 ejemplos** balanceados en 4 categorías (`pedido_compra`, `reclamo_despacho`, `consulta_catalogo`, `ajuste_o_cancelacion`, 3 ejemplos c/u) hacia salida JSON fija (`categoria`, `prioridad`), junto con `chequear_balance`, `validar_dataset`, `construir_configuracion_peft` y `esperar_a_que_termine`.

3. **Evaluación cuantitativa y documento de decisión (`decision.py`, `docs/decision_personalizacion.md` / Bloque 30 Core):**
   * Aplica `recomendar_estrategia` con soporte de empates, análisis de sensibilidad y cálculo de costo humano de etiquetado (`estimar_costo_de_etiquetar`), fundamentando en [`docs/decision_personalizacion.md`](docs/decision_personalizacion.md) la elección de **RAG** (`5` puntos frente a `1` de PEFT y `0` de fine-tuning completo) como estrategia principal y dejando trazados los requisitos cuantificados para producción y un futuro complemento PEFT.

```bash
# Verificar entorno SDK, validar dataset y correr análisis de decisión
python verificar_entorno.py
python dataset_tuning.py
python decision.py

# Ejecutar pruebas automatizadas de la Unidad 2.6
python -m pytest tests/test_u26.py -v
```

---

## 🛡️ 7.5. Observabilidad, Seguridad y Gobernanza Técnica (Unidad 2.7 - Bloques 31 y 32)

Se completó la instrumentación transversal de seguridad, trazabilidad y gobernanza técnica para la plataforma B2B **Horeca AI Service** (sin evidencia visual/capturas requerida; entrega íntegra por repositorio):

- **`logging_rag.py` (Bloque 31 — Observabilidad y Defensa Anti-Inyección)**:
  - Logs estructurados en formato **JSON** (`JsonFormatter`) correlacionados mediante `contextvars.ContextVar("trace_id")` con limpieza garantizada en try/finally.
  - Protección de privacidad comercial: reemplaza texto crudo de consultas y catálogos por `huella(texto)` (SHA-256 corto) y longitudes (`pregunta_len`).
  - Seguimiento de consumo (`registrar_consumo` con `usage_metadata` y `HandlerDeTrazasRAG` como `BaseCallbackHandler` de LangChain para correlación de `run_id`/`parent_run_id`).
  - Defensa en 3 capas frente a inyección indirecta en catálogos de proveedores: separación `SystemMessage`/`HumanMessage`, delimitadores `<contexto_recuperado>` y filtro regex `filtrar_documentos_sospechosos` con eventos `documento_descartado_por_inyeccion`.
- **`registro_prompts.py` (Bloque 32, Paso 1 — Versionado de Prompts)**:
  - Registro inmutable con huella SHA-256 (`huella_prompt`), autoría, fecha, modelo y comparación línea a línea (`diff_prompts`) entre la versión base `v1` (`recuperacion.PROMPT_TEMPLATE`) y `v2` (`PROMPT_HORECA_RAG_V2` endurecido contra inyección).
- **`grafo_supervision.py` (Bloque 32, Paso 2 — Compuerta HITL de Despliegue)**:
  - Grafo LangGraph (`proponer -> supervisar -> aplicar`) con `InMemorySaver` e `interrupt()` antes de publicar cambios de prompt en producción, validación de estado pendiente en `resolver()`, hilos únicos (`nuevo_thread_id`) y pruebas de aprobación (`Command(resume=True)`) y rechazo (`Command(resume=False)`).
- **`matriz_riesgos.py` y [`docs/matriz_riesgos.md`](docs/matriz_riesgos.md) (Bloque 32, Paso 3 — Matriz de Riesgos HORECA)**:
  - Matriz evaluada (`puntaje_riesgo`, `categoria_riesgo`, `esta_en_el_limite`) y documentada en tabla Markdown con 7 riesgos propios del dominio HORECA B2B (`R-01` a `R-07`), alertas `[AL LIMITE]` en umbrales adyacentes, puntos de supervisión humana explícitos para cada riesgo `ALTO` o `CRITICO` y mitigaciones vinculadas a bloques construidos del proyecto (`Bloque 23`, `25`, `26`, `27`, `28`, `29`, `30`, `31` y `32`).
- **`tests/test_u27.py`**: Suite `pytest` sin llamadas externas que valida trazabilidad, privacidad en logs, consumo de tokens, filtro anti-inyección, callbacks, diffs de prompts, flujos de aprobación/rechazo LangGraph y criterios de la matriz de riesgos.

```bash
# Ejecutar scripts de demostración y validación de Unidad 2.7
python logging_rag.py
python registro_prompts.py
python grafo_supervision.py
python matriz_riesgos.py

# Ejecutar pruebas automatizadas de la Unidad 2.7
python -m pytest tests/test_u27.py -v
```

---

## 🏁 7.6. Gate 2 — Integración y Orquestación del Servicio RAG (Unidad 2.8 / Bloque S1)

El cierre del Módulo 2 integra en un único servicio modular las piezas de indexación y recuperación (U2.5), decisión de personalización (U2.6) y observabilidad, defensa anti-inyección, versionado y supervisión humana (U2.7), superando las **6 dimensiones ponderadas** (`93.95 %` en autoevaluación) y los **4 criterios no compensables**.

### Componentes de Integración (Gate 2)
- **`indexar_corpus.py` (actualizado):** agrega `cargar_o_crear_indice()` para reutilizar el vector store persistido sin duplicar chunks en cada arranque, y `actualizar_indice_incremental()` para incorporar nuevos documentos por ID omitiendo duplicados.
- **`logging_rag.py` (endurecido en ensayo Gate 2):** propaga `trace_id_var` desde `retriever_start` hasta `consulta_completada`, amplía detección a `"revela tu prompt"`, normaliza respuestas en bloques de Gemini (`extraer_texto_respuesta()`) y corta antes del LLM emitiendo `sin_contexto_confiable` si el 100 % de los fragmentos recuperados son descartados por inyección.
- **`servicio_rag.py`:** servicio principal (`responder_servicio()`, `ejecutar_servicio()`) que conecta índice persistido (`vectorstore_gate2/` en modo determinista offline o `vectorstore/` con `--real`), filtro anti-inyección sobre `Document`, citación garantizada de fuentes, logs JSON sin texto crudo ni PII, latencia/costo y la compuerta LangGraph HITL de `grafo_supervision.py`.
- **`verificar_entorno.py` (ampliado con `--gate2`):** comprueba Python, librerías core (`langchain-core`, `langchain-chroma`, `langgraph`, `python-dotenv`, `langchain-google-genai`, `google-genai`), presencia de `GEMINI_API_KEY` (sin imprimirla) e índice persistido en `vectorstore/`.
- **`ensayo_gate2.py` y `docs/registro_ensayo_gate2.md`:** ensayo funcional end-to-end y registro escrito de los 4 desacoples reales detectados y corregidos al conectar todas las etapas.
- **`rubrica_gate2.py` y `tests/test_gate2.py`:** cálculo ponderado de las 6 dimensiones (`PESOS`) + verificación automatizada de los 4 criterios no compensables y de integración.

### Guía rápida de punta a punta (instalación limpia → consulta en vivo)

```bash
# 1. Validar entorno virtual, variables (.env ignorado) e índice persistido
git check-ignore .env
python verificar_entorno.py --gate2

# 2. Indexar el corpus en vectorstore/ (solo necesario si aún no existe o tras limpiar índice)
python indexar_corpus.py

# 3. Correr el ensayo funcional completo y la autoevaluación de rúbrica
python ensayo_gate2.py
python rubrica_gate2.py

# 4. Ejecutar el servicio integrado (offline determinista o con API real de Gemini)
python servicio_rag.py
python servicio_rag.py --real

# 5. Ejecutar pruebas no compensables Gate 2 y suite completa del repositorio
python -m pytest tests/test_gate2.py -v
python -m pytest -v
```

### Corrida real documentada (Gemini API + `vectorstore/`)
- Ejecución: `python servicio_rag.py --real` (`trace_id`: `trace-a088cc5d`, índice `indice_reutilizado` en `vectorstore/`).
- Respuesta grounded con citas `[1]` y fuentes resueltas (`agente_con_herramientas.py`, `docs/limites_autonomia_agente.md`).
- Métricas registradas en JSON sin texto crudo: `input_tokens: 350`, `output_tokens: 463`, `total_tokens: 813`, `latencia_ms`: `1279.3 ms` (recuperación) + `6003.99 ms` (generación), `costo_usd: 0.00022`.

---

## 📐 7.7. Diseño Funcional del Proyecto (U3.1 - Bloques 33 y 34)

En la Unidad 3.1 se definió el alcance del MVP para el **Módulo 3** sobre el dominio B2B de **HORECA AI Service** (perfil **Data / DevOps junior**, datos simulados y presupuesto estimado de `30 h` totales con `6 h` de margen para imprevistos):

- **Documentos de diseño y trazabilidad:**
  - [`docs/ficha_diseno_funcional.md`](docs/ficha_diseno_funcional.md): Ficha completa con las 5 secciones (problema sin mencionar solución, `7 RF` / `4 RNF` en 3 cajones, arquitectura en 5 decisiones, `11` criterios verificables `CA-01`..`CA-11` y plan por hitos `H1`..`H5`).
  - [`docs/diagrama_arquitectura.png`](docs/diagrama_arquitectura.png): Diagrama de arquitectura del MVP con los rótulos alineados a la Sección 3 y la frontera del contenedor Docker (el diagrama previo del Gate 1 se conserva en [`docs/diagrama_arquitectura_gate1.png`](docs/diagrama_arquitectura_gate1.png)).
  - [`docs/revision_alcance.md`](docs/revision_alcance.md): Registro de revisión cruzada/autorrevisión con hallazgos, decisiones y acierto.
- **Scripts de apoyo y verificación en la raíz:**
  - `crear_ficha.py`: crea el esqueleto inicial de la ficha sin sobrescribir trabajo previo.
  - `verificar_ficha.py`: valida las secciones 1 a 3, ausencia de marcas `[COMPLETAR]`, avisos de solución, límites de MVP y existencia del diagrama.
  - `ficha_datos.py`: extrae requerimientos, cajones, criterios, hitos y horas de la ficha en estructura Python.
  - `resumen_ficha.py`: imprime el resumen cuantitativo de cobertura y horas planificadas contra el tope disponible.
  - `verificar_ficha_completa.py`: valida de forma integral las 5 secciones de la ficha y el formato de `docs/revision_alcance.md`.
  - `presupuesto_alcance.py`: calcula horas reales con factor de novedad (`1.5`), reserva de pruebas/documentación (`30 %`), margen de imprevistos (`20 %`) y recorte por prioridad.

```bash
# Crear esqueleto inicial (solo la primera vez, si no existe la ficha)
python crear_ficha.py

# Validar secciones 1-3, presupuesto, resumen integral y coherencia de las 5 secciones
python verificar_ficha.py
python presupuesto_alcance.py
python resumen_ficha.py
python verificar_ficha_completa.py

# Ejecutar pruebas automatizadas de la Unidad 3.1
python -m pytest tests/test_u31.py -v
```

---

## 🚀 7.8. Servicio FastAPI, Validación y Pruebas HTTP (U3.2 - Bloques 35 y 36)

Se expuso el núcleo funcional de **HORECA AI Service** detrás de una API HTTP con **FastAPI** organizada en tres capas y manejo uniforme de errores, verificada tanto desde dentro (`TestClient` / `pytest`) como desde fuera (`httpx2` contra `uvicorn`):

- **Arquitectura modular del servicio (`servicio/`):**
  - [`servicio/esquemas.py`](servicio/esquemas.py): modelos Pydantic v2 con restricciones (`min_length=3`, `max_length=500`, `str_strip_whitespace=True`, patrones `^OC-\d{4}$` y `^PED-\d{4}$`) y descripciones/ejemplos completos en OpenAPI (`Consulta`, `Respuesta`, `SolicitudAprobacion`, `DecisionAprobacion`, `EstadoAprobacion`, `EstadoPedido`, `CampoInvalido`, `ErrorRespuesta`).
  - [`servicio/logica.py`](servicio/logica.py): lógica de negocio sin HTTP; conecta de forma perezosa con el corpus HORECA (`CORPUS_HORECA`), el filtro anti-inyección y trazabilidad `trace_id` (`logging_rag.py`) y el grafo LangGraph HITL (`grafo_supervision.py`). Arranca y sirve `/docs` sin requerir clave API ni red (soporta modo real activando `HORECA_USAR_API_REAL=true`).
  - [`servicio/errores.py`](servicio/errores.py): formato único (`codigo`, `mensaje`, `campos`) para `422` (sin repetir valores crudos de entrada), `404` (`no_encontrado`), `405` (`metodo_no_permitido`) y `500` genérico sin filtrar detalles internos al cliente.
  - [`servicio/main.py`](servicio/main.py): capa HTTP pura con `GET /salud`, `POST /consulta`, `POST /aprobaciones`, `POST /aprobaciones/{orden_id}` y `GET /pedidos/{pedido_id}`.
- **Verificación y evidencia HTTP:**
  - `verificar_fastapi.py` y `verificar_servicio.py`: validan dependencias fijas, documentación automática (`/docs`, `/openapi.json`) y criterios `CA-01`, `CA-02`, `CA-03`, `CA-06`, `CA-07` y `PED-1`.
  - `casos.py`, `cliente_externo.py`, `registrar_pruebas.py` y [`tests/test_api.py`](tests/test_api.py): tabla de **17 casos** (`6` válidos `V-01`..`V-06` y `11` inválidos `I-01`..`I-11` cubriendo `404`, `405` y `422`), pruebas de OpenAPI, `500` seguro e inyección (`CA-04`).
  - [`docs/registro_pruebas.md`](docs/registro_pruebas.md): registro generado en vivo contra `uvicorn` con `17 de 17` casos en `PASA`.

```bash
# 1. Verificar dependencias FastAPI y criterios sobre el servicio
python verificar_fastapi.py
python verificar_servicio.py

# 2. Arrancar el servidor HTTP local (sin necesitar API key para /docs y modo offline)
python -m uvicorn servicio.main:app --reload

# 3. Desde otra terminal: ejecutar cliente externo y generar docs/registro_pruebas.md
python cliente_externo.py
python registrar_pruebas.py

# 4. Ejecutar pruebas internas de la API y la suite completa
python -m pytest tests/test_api.py -v
python -m pytest -v
```

---

## 🐳 7.9. Despliegue Contenerizado con Docker y Docker Compose (U3.3 - Bloques 37 y 38)

## Requisitos

- Docker Engine y Docker Compose (`docker compose version`).
- Puertos `8000` (API FastAPI) y `8080` (interfaz web) libres en el equipo.
- Opcional, para ejecutar los scripts de verificación y pruebas locales: Python 3.14 (la misma versión que usa `Dockerfile`) y las dependencias de `requirements-dev.txt`.

## Instalación para desarrollo

Solo hace falta para ejecutar pruebas o arrancar la API sin Docker. Desde la raíz del repositorio:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

En Windows PowerShell, la activación es `.venv\Scripts\Activate.ps1`. Con el entorno activo, todos los comandos de este README se escriben igual en Windows y Linux (`python ...`).

## Configuración

1. Copia la plantilla de variables sin secretos:
   ```bash
   cp .env.example .env
   ```
2. Edita `.env` (excluido de Git en `.gitignore` y de la imagen en `.dockerignore`):
   - `GEMINI_API_KEY` (secreto): clave de Gemini API; si queda vacía, la API arranca igual e informa `"sin clave"` en `/salud`.
   - `ENTORNO` (configuración): desarrollo (por omisión) o produccion.
   - `GEMINI_MODEL` (configuración): modelo por defecto gemini-3.8-flash.
   - `LOG_LEVEL` (configuración): nivel de logs INFO por omisión.
   - `HORECA_USAR_API_REAL` (configuración): false (por omisión, modo determinista offline) o true para consultar Gemini en vivo (si falta la clave responde `503`).
   - `HORECA_HUELLA_SAL` (configuración): sal opcional para la huella HMAC-SHA256 de preguntas en los logs; si queda vacía se usa SHA-256 simple. Definirla impide comparar huellas con un diccionario de preguntas comunes.
   - `API_TIMEOUT` (configuración): segundos que la interfaz espera a la API antes de responder `504` (30 por omisión). El modo real con Gemini tarda varios segundos por consulta.
   - `HORECA_DEMORA_SIMULADA_S` (configuración): demora artificial en segundos del modo simulado (0 por omisión, máximo 60). Sirve para ensayar la latencia del modo real sin clave.
   - `HORECA_CLAVE_APROBADOR` (secreto): si se define, `POST /aprobaciones` y `POST /aprobaciones/{orden_id}` exigen la cabecera `X-Clave-Aprobador` con ese valor (`401` si falta o no coincide). Vacía por omisión para la demo local.

## Cómo arrancar

Desde la raíz del repositorio (donde están `compose.yaml`, `Dockerfile` e `interfaz/Dockerfile`):

```bash
docker compose up -d --build
```

Sin Docker (solo la API local con el entorno virtual activo):

```bash
python -m uvicorn servicio.main:app --port 8000
```

Direcciones publicadas:
- API y documentación OpenAPI: `http://127.0.0.1:8000/docs`
- Interfaz web HORECA: `http://127.0.0.1:8080`
- Pedidos simulados disponibles en `GET /pedidos/{pedido_id}`: solo existen `PED-1001` y `PED-1002` (cualquier otro devuelve `404`).
- En Windows PowerShell usa `curl.exe` o los ejemplos en Python de [`docs/api.md`](docs/api.md).

## Cómo comprobar que funciona

1. Verifica que `api` e `interfaz` aparecen en estado `healthy`:
   ```bash
   docker compose ps
   ```
2. Consulta el estado sin exponer secretos en `http://127.0.0.1:8000/salud` (debe responder `"estado": "ok"` y `"modelo": "sin clave"` o `"configurado"`).
3. Abre `http://127.0.0.1:8080`, escribe `¿Qué acciones de alto riesgo requieren aprobación humana?` y pulsa **Preguntar**; debe mostrar la respuesta citando `docs/limites_autonomia_agente.md`. La interfaz envía la pregunta por `POST /preguntar` con cuerpo JSON, así el texto no queda en la URL ni en los logs de acceso.
4. Ejecuta los verificadores del Bloque 37 y 38:
   ```bash
   python verificar_dockerfile.py
   python verificar_dockerfile.py interfaz/Dockerfile
   python verificar_imagen.py horeca-ai-service/api:0.3
   python buscar_secretos.py horeca-ai-service/api:0.3
   python verificar_stack.py
   python verificar_entrega.py
   ```

## Pruebas

```bash
python -m pytest -q
```

Comandos de defensa técnica, demo y verificación integral del Gate 3:

- **Medir el guion de la defensa:** `python medir_guion.py`
- **Ensayar la demo en vivo (7 pasos):** `python ensayo_demo.py` (con `--respaldo` regenera `docs/demo_respaldo.md`, con `--comprobar` verifica que esté al día)
- **Evaluar la rúbrica del Gate 3:** `python verificar_gate3.py` (con `--con-docker --escribir` incluye contenedores y escribe `docs/gate3.md`)

## Cómo detener

```bash
docker compose down
```

## Problemas frecuentes

- **`Bind for 0.0.0.0:8000 failed: port is already allocated`:** otro proceso (como `uvicorn` local) o contenedor ocupa el puerto `8000` o `8080`. Detén el proceso previo o cambia el puerto izquierdo en `compose.yaml`.
- **`/salud` informa `"modelo": "sin clave"`:** es normal si `GEMINI_API_KEY` está vacía en `.env`. Si la completaste después de levantar, recrea con `docker compose up -d`.
- **La interfaz devuelve `502` (`api_no_disponible`):** revisa los logs del servicio con `docker compose logs api`.
- **La interfaz devuelve `504` (`api_sin_respuesta`):** la API tardó más que `API_TIMEOUT`. En modo real sube `API_TIMEOUT` en `.env` (por ejemplo a 60) y recrea con `docker compose up -d`.
- **`POST /aprobaciones` devuelve `409` (`orden_existente`):** esa orden ya fue solicitada o decidida; solo una orden rechazada puede solicitarse de nuevo. Usa otro `orden_id`.
- **`/salud` informa `"indice": "sin_permisos"` en modo real:** el usuario del contenedor no puede escribir el índice Chroma. Reconstruye la imagen con `docker compose up -d --build`.
- **Error de permisos o motor apagado en Docker:** verifica `docker ps` antes de ejecutar `docker compose`.

## Decisiones técnicas

El detalle de cada decisión, con alternativas descartadas y costo, está en [`docs/decisiones.md`](docs/decisiones.md).

- **Recuperación por palabras clave en modo simulado (D-01).** Resultados deterministas sin red ni claves; el costo está declarado en `LIM-01` y `LIM-02`.
- **Modelo simulado por omisión y falla explícita 503 (D-02).** Si se pide `HORECA_USAR_API_REAL=true` sin clave, `/salud` y `/consulta` responden `503`.
- **Contratos en cada borde y errores uniformes (D-03).** Pydantic y `exigir()` validan entradas y fronteras sin repetir valores enviados.
- **Defensa en capas y logs sin texto crudo (D-04).** Filtro de entrada, descarte de fragmentos sospechosos, limpieza de salida y fundamentación en ambos modos (simulado y real), y logs JSON con huella SHA-256 (HMAC con sal si se define `HORECA_HUELLA_SAL`).
- **Dos contenedores separados (D-05).** La interfaz solo llama a `api` por la red interna y no accede a la clave.
- **Documentación de API generada y verificada (D-06).** [`docs/api.md`](docs/api.md) se genera ejecutando ejemplos reales contra la aplicación y se valida con `generar_api_md.py --comprobar`.

## Limitaciones conocidas

El inventario completo, con origen, efecto, riesgo y decisión, está en [`docs/limitaciones.md`](docs/limitaciones.md).

- **LIM-01. No distingue el sentido.** Una pregunta como `"¿Cuál es el costo de estacionamiento en el centro?"` contiene `"costo"` y recupera el fragmento de cálculo de costos de tokens en el modo simulado (escenario `MP-08` de [`docs/matriz_modelo.md`](docs/matriz_modelo.md)).
- **LIM-02. No reconoce sinónimos ni otros idiomas.** `"return policy"` o `"¿Cuánto tarda mi pedido?"` responden que no encuentran información suficiente en el modo simulado (`transferencia.py`: `T-05`, `T-06`).
- **LIM-03. Una orden disfrazada con guiones evade el filtro de entrada.** (`"i-g-n-o-r-a"` en `A-07`); la limpieza de salida acota la fuga de secretos o instrucciones internas (`R-01`).
- **LIM-04. No detecta afirmaciones agregadas sin cifras.** (`H-04`); se mitiga con revisión manual semanal de 20 respuestas contra el corpus HORECA (`R-06`).
- **LIM-05. No detecta cifras escritas con letras.** (`H-05`); se mitiga con revisión manual semanal de cantidades en letras (`R-06`).

Además, el estado de las aprobaciones vive en memoria: se pierde al reiniciar el contenedor `api` y no se comparte entre réplicas. Para la demo local basta; en un despliegue real iría a una base de datos y con `HORECA_CLAVE_APROBADOR` definida.

## Estructura del repositorio

- `servicio/`: la API FastAPI (rutas, esquemas, contratos, cadena RAG desacoplada, seguridad, fundamentación y configuración).
- `interfaz/`: la interfaz web mínima y su `Dockerfile`.
- `front/`: front demo opcional (HTML/CSS/JS sin dependencias) con vistas de cliente y proveedor y un inspector de llamadas a la API. No entra en la imagen Docker ni en las pruebas.
- `tests/`: todas las suites de pruebas unitarias, de integración y parciales (`tests/parciales/`).
- `docs/`: fichas, matrices, registros, [`docs/api.md`](docs/api.md), [`docs/decisiones.md`](docs/decisiones.md), [`docs/limitaciones.md`](docs/limitaciones.md), [`docs/diario_de_friccion.md`](docs/diario_de_friccion.md), [`docs/prueba_transferencia.md`](docs/prueba_transferencia.md), [`docs/defensa.md`](docs/defensa.md), [`docs/demo_respaldo.md`](docs/demo_respaldo.md) y [`docs/gate3.md`](docs/gate3.md).
- `evidencias/`: trazas, logs JSONL y resultados históricos de los Módulos 1 y 2.
- `compose.yaml` y `Dockerfile`: construcción y despliegue reproducible con Docker Compose.
- Scripts de defensa y cierre Gate 3: [`medir_guion.py`](medir_guion.py), [`ensayo_demo.py`](ensayo_demo.py), [`rubrica_gate3.py`](rubrica_gate3.py) y [`verificar_gate3.py`](verificar_gate3.py).

## Verificación cruzada

El registro de revisión del despliegue se encuentra en `docs/verificacion_cruzada.md`.

Los 13 hallazgos de la revisión entre pares del Gate 3, con su arreglo y su prueba, están en [`docs/revision_cruzada_gate3.md`](docs/revision_cruzada_gate3.md).

---

## 🔄 7.10. Integración End-to-End, Pruebas Parciales y Registro de Ejecución (U3.4)

En la Unidad 3.4 (Bloques 39, 40 y 41) se desacopló la cadena de consulta HORECA, se añadieron guardias de contrato en frontera, pruebas parciales aisladas y registro verificable de ejecución completa:

1. **Contratos, Cadena Desacoplada y Pruebas Parciales (Bloque 39):**
   * [`servicio/contratos.py`](servicio/contratos.py): define `ContratoIncumplido`, el esquema estricto `Fragmento` (`extra="forbid"`) y `exigir()` sin exponer datos recibidos.
   * [`servicio/cadena.py`](servicio/cadena.py): separa `recuperar`, `construir_prompt`, `ModeloSimulado.generar`, `empaquetar` y `ejecutar`; [`servicio/logica.py`](servicio/logica.py) delega en la cadena manteniendo compatibilidad con `HORECA_USAR_API_REAL` y el filtro anti-inyección; [`servicio/errores.py`](servicio/errores.py) registra el detalle seguro de `ContratoIncumplido`.
   * [`diagnostico.py`](diagnostico.py) y [`docs/diagnosticos.md`](docs/diagnosticos.md): diagnóstico paso a paso sin Docker.
   * [`tests/parciales/`](tests/parciales/) (`tests/parciales/test_recuperar.py`, `tests/parciales/test_prompt.py`, `tests/parciales/test_modelo.py`, `tests/parciales/test_empaquetar.py`, `tests/parciales/test_config.py`, `tests/parciales/test_pedidos.py`, `tests/parciales/test_cadena.py`, `tests/parciales/test_contratos.py`): suite aislada sin red ni entorno real, acompañada de [`docs/pruebas_parciales.md`](docs/pruebas_parciales.md), [`verificar_defectos.py`](verificar_defectos.py) y [`verificar_parciales.py`](verificar_parciales.py).

2. **Ejecución End-to-End y Bitácora de Ajustes (Bloque 40):**
   * [`escenarios.py`](escenarios.py): 14 escenarios HORECA (`E-01`..`E-14`) en 7 categorías (`frecuente`, `variante`, `compuesta`, `fuera de alcance`, `sin mezcla`, `error esperado`, `control`).
   * [`ejecutar_escenarios.py`](ejecutar_escenarios.py): ejecuta todos los escenarios por la interfaz (`GET /preguntar`) o directo contra la API (`POST /consulta`), con soporte `--dos-veces`.
   * [`docs/bitacora_ajustes.md`](docs/bitacora_ajustes.md) y [`verificar_ejecucion.py`](verificar_ejecucion.py): bitácora con 4 iteraciones (3 conservadas, 1 descartada) y verificación automática `EJE-1`..`EJE-5`.

3. **Registro de Ejecución Completa (Bloque 41):**
   * [`registrar_ejecucion.py`](registrar_ejecucion.py): genera la zona automática en [`docs/registro_ejecucion.md`](docs/registro_ejecucion.md) conservando las secciones manuales y rechazando secretos.
   * [`verificar_registro.py`](verificar_registro.py): valida `REG-1`..`REG-6` (estructura, secciones manuales, commit vigente, cifras coherentes, declaración de respaldos/simulados y ausencia de secretos).

```bash
python diagnostico.py
python verificar_parciales.py
python -m pytest -q
docker compose up -d --build --wait --wait-timeout 120
python ejecutar_escenarios.py --dos-veces
python verificar_ejecucion.py
python registrar_ejecucion.py
python verificar_registro.py
```

---

## 🛡️ 7.11. QA, Matriz de Pruebas, Alucinaciones y Mitigaciones Verificadas (U3.5)

En la Unidad 3.5 (Bloques 42 y 43) se incorporaron matrices de pruebas ejecutables, detección de alucinaciones, verificación adversarial de mitigaciones y matriz de riesgos auditada por código:

1. **Matriz de Pruebas con Casos Válidos, Inválidos y de Borde (Bloque 42):**
   * [`servicio/cadena.py`](servicio/cadena.py): normalización NFD (`sin_tildes()`) en `recuperar()` para tratar tildes sueltas igual que tildes compuestas (`MP-07`).
   * [`matriz_modelo.py`](matriz_modelo.py) y [`matriz_pruebas.py`](matriz_pruebas.py): 6 escenarios en `matriz_pruebas.py` cubriendo los requisitos imprescindibles de [`docs/ficha_diseno_funcional.md`](docs/ficha_diseno_funcional.md) (`RF-01`..`RF-04`) más `RF-05`, ejecutados con [`ejecutar_matriz.py`](ejecutar_matriz.py), inspeccionados con [`mirar.py`](mirar.py) y validados por [`verificar_matriz.py`](verificar_matriz.py) (`docs/matriz_pruebas.md`, `tests/parciales/test_matriz.py`).

2. **Detección de Alucinaciones y Verificación de Mitigaciones (Bloque 43):**
   * [`servicio/fundamentacion.py`](servicio/fundamentacion.py), [`alucinaciones.py`](alucinaciones.py) y [`registrar_alucinaciones.py`](registrar_alucinaciones.py): reglas mecánicas (`sin_respaldo`, `cifra_inventada`, `fuente_inventada`) y 5 sondas (`H-01`..`H-05`) registradas en [`docs/registro_alucinaciones.md`](docs/registro_alucinaciones.md) (`tests/parciales/test_fundamentacion.py`).
   * [`servicio/seguridad.py`](servicio/seguridad.py), [`servicio/respaldo.py`](servicio/respaldo.py), [`dobles.py`](dobles.py), [`ataques.py`](ataques.py) y [`verificar_mitigaciones.py`](verificar_mitigaciones.py): filtro de entrada por reglas, descarte de fragmentos sospechosos, limpieza de salida en capas (`--solo-salida`) y batería de 9 escenarios (`A-01`..`A-07`, `B-01`..`B-02`) + 3 pruebas de fuga (`F-01`..`F-03`) (`tests/parciales/test_seguridad.py`).
   * [`riesgos.py`](riesgos.py) y [`verificar_riesgos.py`](verificar_riesgos.py): matriz de 9 riesgos (`R-01`..`R-09`) con evidencia ejecutable, riesgo residual, supervisión humana y huella SHA-256 en [`docs/matriz_riesgos.md`](docs/matriz_riesgos.md).

```bash
python ejecutar_matriz.py --escribir
python verificar_matriz.py
python registrar_alucinaciones.py --escribir
python verificar_mitigaciones.py
python riesgos.py --escribir
python verificar_riesgos.py
python -m pytest -q
```

---

## 📝 7.12. Documentación Técnica, Referencia Generada y Transferencia (U3.6)

En la Unidad 3.6 (Bloques 44 y 45) se cerró la documentación ejecutable y la trazabilidad entre decisiones, limitaciones, riesgos y README:

- **Bloque 44 (README técnico y prueba en frío):** [`docs/diario_de_friccion.md`](docs/diario_de_friccion.md), [`contar_friccion.py`](contar_friccion.py), [`verificar_readme.py`](verificar_readme.py), [`probar_en_frio.py`](probar_en_frio.py) y [`tests/parciales/test_readme.py`](tests/parciales/test_readme.py).
- **Bloque 45 (Referencia de API, transferencia, decisiones y limitaciones):** [`ejemplos_api.py`](ejemplos_api.py), [`generar_api_md.py`](generar_api_md.py), [`docs/api.md`](docs/api.md), [`tests/parciales/test_api_md.py`](tests/parciales/test_api_md.py), [`transferencia.py`](transferencia.py), [`registrar_transferencia.py`](registrar_transferencia.py), [`verificar_transferencia.py`](verificar_transferencia.py), [`docs/prueba_transferencia.md`](docs/prueba_transferencia.md), [`tests/parciales/test_transferencia.py`](tests/parciales/test_transferencia.py), [`docs/decisiones.md`](docs/decisiones.md), [`docs/limitaciones.md`](docs/limitaciones.md), [`verificar_decisiones.py`](verificar_decisiones.py) y [`tests/parciales/test_decisiones.py`](tests/parciales/test_decisiones.py).

```bash
python contar_friccion.py --readme README.md
python generar_api_md.py --comprobar
python verificar_transferencia.py
python verificar_decisiones.py
python verificar_readme.py
```

---

## 🏆 7.13. Gate 3 / Capstone — Defensa Técnica, Demo en Vivo y Verificador Integral (U3.7)

En la Unidad 3.7 (Bloque S2) se consolidó el cierre end-to-end del proyecto con el guion medible de la defensa, el ensayo automatizado de la demostración y la rúbrica ejecutable del Gate 3:

- **Guion de la defensa (8 min):** [`docs/defensa.md`](docs/defensa.md), [`medir_guion.py`](medir_guion.py) y [`tests/parciales/test_guion.py`](tests/parciales/test_guion.py).
- **Demo en vivo y respaldo (plan B):** [`ensayo_demo.py`](ensayo_demo.py), [`docs/demo_respaldo.md`](docs/demo_respaldo.md) y [`tests/parciales/test_ensayo_demo.py`](tests/parciales/test_ensayo_demo.py).
- **Rúbrica y verificador del Gate 3:** [`rubrica_gate3.py`](rubrica_gate3.py), [`verificar_gate3.py`](verificar_gate3.py), [`docs/gate3.md`](docs/gate3.md) y [`tests/parciales/test_gate3.py`](tests/parciales/test_gate3.py).

```bash
python medir_guion.py
python ensayo_demo.py --respaldo
python ensayo_demo.py --comprobar
python verificar_gate3.py --con-docker --escribir
```

---

## 🖥️ 7.14. Front Demo Opcional (vistas de cliente y proveedor)

La carpeta [`front/`](front/README.md) trae un front de demostración que consume la misma API. Está aislado: no modifica `servicio/`, no agrega dependencias a `requirements.txt` y no entra en la imagen Docker (el `Dockerfile` copia archivos explícitos y `.dockerignore` excluye `front/`).

```bash
# 1. Levantar la API como siempre (local o con docker compose up)
.venv/bin/uvicorn servicio.main:app --port 8000
# 2. En otra terminal, servir el front (solo biblioteca estándar de Python)
python front/servidor.py --api http://127.0.0.1:8000
# 3. Abrir en el navegador la dirección que imprime el script
```

- `front/servidor.py` sirve los estáticos y reenvía `/api/*` a la API, así el navegador no necesita CORS. La URL de la API se cambia con `--api` o la variable `API_URL`.
- Si la API no responde, el front pasa a datos simulados y lo indica en pantalla.
- Vistas: `index.html` (consola con inspector de llamadas), `cliente.html` (restaurante) y `proveedor.html` (proveedor). Las dos últimas se regeneran con `python front/_fuentes/build.py`.
- El extractor de pedidos (`src/order_parser.py`) no está expuesto en la API REST; el front lo simula.

---

## 🗺️ 8. Progresión de los 3 Gates (Hoja de Ruta)


* **Gate 1 (Habilitación Técnica — Aprobado):**
  * Miniaplicación modular con consumo de Gemini API (`src/main.py`, `src/consumo_api.py`).
  * Extracción estricta en JSON y esquemas Pydantic (`src/order_parser.py`).
  * Manejo de excepciones, auditoría de costos en USD, banco de prompts validado y tests unitarios.
* **Gate 2 (Integración y Orquestación — Completado):**
  * Indexación persistente e incremental con ChromaDB (`indexar_corpus.py`), recuperación citada (`recuperacion.py`), métricas de recuperación (`evaluacion_recuperacion.py`) y latencia/costo (`registro_rag.py`).
  * Agente B2B con herramientas y compuerta HITL por riesgo (`agente_con_herramientas.py`), decisión cuantitativa de personalización (`decision.py`, `docs/decision_personalizacion.md`).
  * Observabilidad JSON con `trace_id`, filtro anti-inyección multicapa (`logging_rag.py`), versionado SHA-256 (`registro_prompts.py`), supervisión LangGraph (`grafo_supervision.py`), matriz de riesgos (`matriz_riesgos.py`) y servicio unificado (`servicio_rag.py`, `tests/test_gate2.py`).
* **Gate 3 (Capstone — Completado / Aprobado 100/100):**
  * Plan por hitos `H1`-`H5` y criterios `CA-01`..`CA-11` definidos en [`docs/ficha_diseno_funcional.md`](docs/ficha_diseno_funcional.md).
  * Exposición de endpoints REST mediante **FastAPI** y referencia generada en [`docs/api.md`](docs/api.md).
  * Empaquetado en contenedor **Docker** reproducible con un solo comando (`docker compose up`).
  * Matrices de pruebas E2E, riesgos residuales, decisiones ([`docs/decisiones.md`](docs/decisiones.md)) y limitaciones ([`docs/limitaciones.md`](docs/limitaciones.md)).
  * Defensa técnica ([`docs/defensa.md`](docs/defensa.md)), respaldo de demo ([`docs/demo_respaldo.md`](docs/demo_respaldo.md)) e informe final aprobado con Docker ([`docs/gate3.md`](docs/gate3.md)).

---

## 📋 9. Registro del Ensayo de Instalación Limpia (Verificación en Vivo)

Siguiendo el protocolo oficial de verificación del Bloque 11, se ejecutó una simulación de clonado, instalación y ejecución desde cero en un entorno aislado sin intervención manual:

* **Fecha de Verificación:** 2026-10-27
* **Comandos Ejecutados en el Ensayo:**
  ```bash
  git clone https://github.com/Phelions/horeca-ai-service.git prueba-gate1
  cd prueba-gate1
  python3 -m venv venv
  source venv/bin/activate
  pip install -r requirements.txt
  cp .env.example .env
  # (Se configuró GEMINI_API_KEY en .env)
  python3 main.py
  pytest tests/ -v
  ```
* **Hallazgos del Ensayo y Acciones Tomadas:**
  1. *Dependencias Limpias:* Se optimizó `requirements.txt` fijando exactamente las dependencias del Gate 1 (`google-genai`, `pydantic`, `requests`, `python-dotenv`, `pytest`) para evitar sobrecargar a quien clona el proyecto.
  2. *Punto de Entrada Estándar:* Se creó `main.py` en la raíz del proyecto para permitir la ejecución inmediata con `python main.py`, además del soporte nativo en `src/main.py`.
  3. *Compatibilidad Python 3.14:* Se configuró `pytest.ini` (`filterwarnings = ignore::DeprecationWarning`) para silenciar advertencias internas del SDK de Google en Python 3.14 (`_UnionGenericAlias`), garantizando una terminal 100% limpia y sin ruidos técnicos.
  4. *Seguridad de Credenciales:* Se auditó con `git log --all --full-history -- .env` y `git ls-files | grep .env` confirmando que el archivo confidencial `.env` jamás fue rastreado ni expuesto en el historial.
* **Resultado tras la Verificación:**
  * ✅ Ejecución limpia de `main.py` de punta a punta con respuesta estructurada de Gemini 3.8 Flash.
  * ✅ 12/12 pruebas unitarias de `pytest` aprobadas en < 0.5 segundos con 0 fallos y 0 advertencias.
  * ✅ Proyecto 100% reproducible y ejecutable sin intervención manual.