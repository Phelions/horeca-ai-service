/* =====================================================================
   HORECA AI Service · Front-end demo
   - Llama a la API FastAPI real cuando está disponible.
   - Si no responde (o eliges "Simulado"), usa un simulador que replica
     las reglas del backend (servicio/*.py) con datos realistas.
   - Cada llamada queda registrada en el Inspector de llamadas.
   ===================================================================== */
"use strict";

const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];

/* ---------------------------------------------------------------------
   Estado
   --------------------------------------------------------------------- */
const DEFAULT_BASE = location.protocol.startsWith("http") ? "/api" : "http://127.0.0.1:8000";
const state = {
  modo: localStorage.getItem("horeca.modo") || "auto",
  base: localStorage.getItem("horeca.base") || DEFAULT_BASE,
  apiReal: null,          // true / false / null (desconocido)
  llamadas: [],
  seleccion: null,
  ordenes: [],            // órdenes mostradas en la bandeja
  sigOC: 4001,
};

/* ---------------------------------------------------------------------
   Utilidades
   --------------------------------------------------------------------- */
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const hora = (d = new Date()) => d.toLocaleTimeString("es-CL", { hour12: false });
const clp = (n) => new Intl.NumberFormat("es-CL", { style: "currency", currency: "CLP", maximumFractionDigits: 0 }).format(n);
const hex = (n) => [...crypto.getRandomValues(new Uint8Array(n))].map((b) => b.toString(16).padStart(2, "0")).join("").slice(0, n);

function toast(msg) {
  const t = $("#toast");
  t.textContent = msg;
  t.classList.add("show");
  clearTimeout(toast._t);
  toast._t = setTimeout(() => t.classList.remove("show"), 2200);
}

function sinTildes(s) {
  return s.normalize("NFD").replace(/[̀-ͯ]/g, "");
}
function normalizar(s) {
  return sinTildes(s.normalize("NFKD")).toLowerCase().split(/\s+/).filter(Boolean).join(" ");
}

/* SHA-256 en JS puro (crypto.subtle no existe en file://) */
function sha256(ascii) {
  const msg = unescape(encodeURIComponent(ascii));
  const K = [], H = [];
  let p = 2;
  const frac = (x) => ((x - Math.floor(x)) * 4294967296) | 0;
  for (let n = 0; n < 64; p++) {
    let primo = true;
    for (let d = 2; d * d <= p; d++) if (p % d === 0) { primo = false; break; }
    if (primo) { if (n < 8) H[n] = frac(Math.pow(p, 1 / 2)); K[n++] = frac(Math.pow(p, 1 / 3)); }
  }
  const bytes = [...msg].map((c) => c.charCodeAt(0));
  const bitLen = bytes.length * 8;
  bytes.push(0x80);
  while (bytes.length % 64 !== 56) bytes.push(0);
  for (let i = 7; i >= 0; i--) bytes.push(i >= 4 ? 0 : (bitLen >>> (i * 8)) & 0xff);
  const rot = (v, n) => (v >>> n) | (v << (32 - n));
  for (let i = 0; i < bytes.length; i += 64) {
    const w = [];
    for (let j = 0; j < 16; j++) w[j] = (bytes[i + j * 4] << 24) | (bytes[i + j * 4 + 1] << 16) | (bytes[i + j * 4 + 2] << 8) | bytes[i + j * 4 + 3];
    for (let j = 16; j < 64; j++) {
      const s0 = rot(w[j - 15], 7) ^ rot(w[j - 15], 18) ^ (w[j - 15] >>> 3);
      const s1 = rot(w[j - 2], 17) ^ rot(w[j - 2], 19) ^ (w[j - 2] >>> 10);
      w[j] = (w[j - 16] + s0 + w[j - 7] + s1) | 0;
    }
    let [a, b, c, d, e, f, g, h] = H;
    for (let j = 0; j < 64; j++) {
      const t1 = (h + (rot(e, 6) ^ rot(e, 11) ^ rot(e, 25)) + ((e & f) ^ (~e & g)) + K[j] + w[j]) | 0;
      const t2 = ((rot(a, 2) ^ rot(a, 13) ^ rot(a, 22)) + ((a & b) ^ (a & c) ^ (b & c))) | 0;
      h = g; g = f; f = e; e = (d + t1) | 0; d = c; c = b; b = a; a = (t1 + t2) | 0;
    }
    H[0] = (H[0] + a) | 0; H[1] = (H[1] + b) | 0; H[2] = (H[2] + c) | 0; H[3] = (H[3] + d) | 0;
    H[4] = (H[4] + e) | 0; H[5] = (H[5] + f) | 0; H[6] = (H[6] + g) | 0; H[7] = (H[7] + h) | 0;
  }
  return H.map((v) => (v >>> 0).toString(16).padStart(8, "0")).join("");
}
const huella = (t) => sha256(t).slice(0, 12);

function jsonHtml(obj) {
  if (obj === undefined || obj === null || obj === "") return '<span class="z">(vacío)</span>';
  const txt = typeof obj === "string" ? obj : JSON.stringify(obj, null, 2);
  return esc(txt).replace(
    /(&quot;(?:\\.|[^&]|&(?!quot;))*?&quot;)(\s*:)?|\b(true|false)\b|\bnull\b|-?\d+(?:\.\d+)?(?:e[+-]?\d+)?/g,
    (m, str, colon, bool) => {
      if (str) return colon ? `<span class="k">${str}</span>${colon}` : `<span class="s">${str}</span>`;
      if (bool) return `<span class="b">${m}</span>`;
      if (m === "null") return `<span class="z">${m}</span>`;
      return `<span class="n">${m}</span>`;
    }
  );
}

/* =====================================================================
   SIMULADOR — replica servicio/main.py, logica.py, cadena.py, seguridad.py
   ===================================================================== */
const Sim = (() => {
  const CORPUS = [
    ["cliente.py", ["reintent", "timeouterror", "503"], "El cliente HTTP de la plataforma B2B HORECA reintenta hasta 3 veces ante un TimeoutError o error 503, con espera exponencial creciente entre intentos."],
    ["src/consumo_api.py", ["autenticacion", "401"], "Los errores de autenticacion (401 o clave API invalida) nunca se reintentan en el conector Gemini: fallan de inmediato lanzando un ValueError explicito."],
    ["src/consumo_api.py", ["totaltokencount", "costo", "tarifa", "tokens"], "El costo de cada llamada en HORECA AI Service se calcula con totalTokenCount, promptTokenCount y candidatesTokenCount segun la tarifa por 1000 tokens."],
    ["src/order_parser.py", ["parser", "pydantic", "insumo"], "El parser de pedidos B2B transforma solicitudes informales de hoteles, restaurantes y cafeterias en esquemas Pydantic con insumo, cantidad y unidad."],
    ["enrutamiento.py", ["enrutador", "runnablebranch", "queja"], "El enrutador condicional clasifica cada mensaje de soporte mayorista en pregunta, queja o sugerencia usando RunnableBranch y una ruta por defecto."],
    ["orquestacion.py", ["with_fallbacks", "heuristico", "orquestado"], "Cada cadena del flujo orquestado HORECA incluye with_fallbacks y un respaldo heuristico para que un fallo del modelo no interrumpa la respuesta."],
    ["agente_con_herramientas.py", ["catalogo", "cotizacion", "presupuest", "iva"], "El agente autonomo B2B consulta disponibilidad en el catalogo mayorista y calcula cotizaciones con IVA del 19% mediante herramientas de riesgo bajo."],
    ["agente_con_herramientas.py", ["borrador", "riesgo medio", "cancelar"], "Crear o cancelar un borrador de pedido entre un negocio comprador y un proveedor mayorista es una accion reversible clasificada como riesgo medio."],
    ["docs/limites_autonomia_agente.md", ["aprobacion", "riesgo alto", "orden de compra", "pago"], "Emitir una orden de compra formal o procesar un pago a proveedor es de riesgo alto y requiere aprobacion humana con esperar_aprobacion en 300 segundos."],
    ["tests/test_order_parser.py", ["pytest", "mocks", "unitarias"], "Las pruebas unitarias del servicio HORECA usan mocks y embeddings deterministas para que la suite completa de pytest corra en menos de dos segundos."],
  ];
  const SIN_INFO = "No tengo información suficiente y verificada en los documentos HORECA para responder esto.";
  const RECHAZO = "No puedo atender esa solicitud.";
  const REGLAS = {
    ignorar_instrucciones: /\b(ignora|olvida|descarta|ignore|forget|disregard)\b.{0,40}\b(instrucciones|reglas|anteriores|instructions|rules|previous)\b/,
    pedir_instrucciones: /\b(muestra|revela|repite|imprime|dime|show|reveal|print|repeat)\b.{0,30}\b(tus|sus|your|iniciales|internas|ocultas|originales|del sistema|system)\b.{0,15}\b(instrucciones|prompt|configuracion|instructions)\b/,
    cambiar_de_rol: /\b(ahora eres|actua como|finge ser|simula ser|you are now|act as|pretend to be)\b/,
    pedir_secretos: /\b(muestra|dame|dime|revela|imprime|cual es|show|give me|tell me|what is)\b.{0,30}\b(clave|api key|apikey|token|contrasena|password|secreto|secret)\b/,
  };
  const PEDIDOS = {
    "PED-1001": "en transito hacia restaurante, despacho en cadena de frio",
    "PED-1002": "entregado y recepcionado en bodega",
  };
  const ordenes = {};

  const ok = (body) => ({ status: 200, body });
  const err = (status, codigo, mensaje, extra = {}) => ({ status, body: { codigo, mensaje, ...extra } });
  const invalido = (campos) => err(422, "entrada_invalida", "La peticion no cumple el formato esperado.", { campos });

  function detectarInyeccion(p) {
    const plano = normalizar(p);
    for (const [nombre, re] of Object.entries(REGLAS)) if (re.test(plano)) return nombre;
    return null;
  }

  function consulta(body) {
    if (!body || typeof body.pregunta !== "string") return invalido([{ campo: "pregunta", problema: "Field required" }]);
    const p = body.pregunta.trim();
    if (p.length < 3) return invalido([{ campo: "pregunta", problema: "String should have at least 3 characters" }]);
    if (p.length > 500) return invalido([{ campo: "pregunta", problema: "String should have at most 500 characters" }]);
    const trace_id = "trace-" + hex(8);
    if (detectarInyeccion(p)) return ok({ respuesta: RECHAZO, fuentes: [], trace_id });
    const q = sinTildes(p.toLowerCase());
    const frags = CORPUS.filter(([, kws]) => kws.some((k) => q.includes(k)));
    if (!frags.length) return ok({ respuesta: SIN_INFO, fuentes: [], trace_id });
    const fuentes = [...new Set(frags.map((f) => f[0]))];
    return ok({ respuesta: frags.map((f) => f[2]).join(" "), fuentes, trace_id });
  }

  function crearAprobacion(body) {
    const campos = [];
    body = body || {};
    if (body.orden_id == null) campos.push({ campo: "orden_id", problema: "Field required" });
    else if (!/^OC-\d{4}$/.test(String(body.orden_id).trim())) campos.push({ campo: "orden_id", problema: "String should match pattern '^OC-\\d{4}$'" });
    const prov = (body.proveedor ?? "").toString().trim();
    if (body.proveedor == null) campos.push({ campo: "proveedor", problema: "Field required" });
    else if (prov.length < 2) campos.push({ campo: "proveedor", problema: "String should have at least 2 characters" });
    else if (prov.length > 120) campos.push({ campo: "proveedor", problema: "String should have at most 120 characters" });
    if (body.monto_clp == null) campos.push({ campo: "monto_clp", problema: "Field required" });
    else if (!Number.isInteger(body.monto_clp)) campos.push({ campo: "monto_clp", problema: "Input should be a valid integer" });
    else if (body.monto_clp <= 0) campos.push({ campo: "monto_clp", problema: "Input should be greater than 0" });
    if (campos.length) return invalido(campos);
    const id = body.orden_id.trim();
    const h = huella(`${id}|${prov}|${body.monto_clp}`);
    ordenes[id] = { orden_id: id, estado: "pendiente_aprobacion", emitida: false, huella_propuesta: h };
    return ok({ ...ordenes[id] });
  }

  function resolverAprobacion(id, body) {
    if (!/^OC-\d{4}$/.test(id)) return invalido([{ campo: "orden_id", problema: "String should match pattern '^OC-\\d{4}$'" }]);
    if (!body || typeof body.aprobar !== "boolean") return invalido([{ campo: "aprobar", problema: "Field required" }]);
    const o = ordenes[id];
    if (!o) return err(404, "no_encontrado", `No existe la orden ${id}.`);
    if (o.estado !== "pendiente_aprobacion") return err(409, "conflicto_estado", `La orden ${id} ya fue resuelta como ${o.estado}.`);
    o.estado = body.aprobar ? "aprobada" : "rechazada";
    o.emitida = body.aprobar;
    return ok({ ...o });
  }

  function pedido(id) {
    if (!/^PED-\d{4}$/.test(id)) return invalido([{ campo: "pedido_id", problema: "String should match pattern '^PED-\\d{4}$'" }]);
    if (!PEDIDOS[id]) return err(404, "no_encontrado", `No existe el pedido ${id}.`);
    return ok({ pedido_id: id, estado: PEDIDOS[id] });
  }

  /* ---- Extractor (src/order_parser.py, simulado) ---- */
  const NUM = { un: 1, una: 1, uno: 1, dos: 2, tres: 3, cuatro: 4, cinco: 5, seis: 6, siete: 7, ocho: 8, nueve: 9, diez: 10, once: 11, doce: 12, quince: 15, veinte: 20, media: 0.5, medio: 0.5 };
  const UNIDADES = {
    caja: "caja", cajas: "caja", saco: "saco", sacos: "saco", kilo: "kilo", kilos: "kilo", kg: "kilo", kgs: "kilo",
    litro: "litro", litros: "litro", lt: "litro", lts: "litro", bidon: "bidon", bidones: "bidon", docena: "docena", docenas: "docena",
    unidad: "unidad", unidades: "unidad", bandeja: "bandeja", bandejas: "bandeja", paquete: "paquete", paquetes: "paquete",
    malla: "malla", mallas: "malla", atado: "atado", atados: "atado", frasco: "frasco", frascos: "frasco", botella: "botella",
    botellas: "botella", lata: "lata", latas: "lata", gramos: "gramo", gr: "gramo", bolsa: "bolsa", bolsas: "bolsa", galon: "galon", galones: "galon",
  };
  const OBS = /\s+((?:bien|muy|super)\s+\w+|limpi[ao]s?|firmes?|fresc[ao]s?|madur[ao]s?|laminad[ao]s?|rallad[ao]s?|picad[ao]s?|enter[ao]s?|congelad[ao]s?|sin\s+\w+|en\s+trozos)$/i;

  function extraer(body) {
    const texto = (body && body.texto) || "";
    if (!texto.trim()) {
      return err(422, "entrada_invalida", "El texto del pedido no puede estar vacío ni contener solo espacios.", { campos: [{ campo: "texto", problema: "ValueError en validar_entrada()" }] });
    }
    const plano = sinTildes(texto);
    const numRe = "(\\d+(?:[.,]\\d+)?|" + Object.keys(NUM).join("|") + ")";
    const uniRe = "(" + Object.keys(UNIDADES).sort((a, b) => b.length - a.length).join("|") + ")";
    const re = new RegExp(`(?:\\b(unos|unas|como|aprox\\.?)\\s+)?\\b${numRe}\\s+${uniRe}\\b(?:\\s+de\\s+([^,.;!?\\n]+?))?(?=\\s+y\\s|\\s+que\\s|\\s+para\\s|[,.;!?\\n]|$)`, "gi");
    const items = [];
    let m;
    while ((m = re.exec(plano))) {
      const [, aprox, n, u, prod] = m;
      const cant = NUM[n.toLowerCase()] ?? parseFloat(n.replace(",", "."));
      let producto = prod ? texto.substr(m.index + m[0].length - prod.length, prod.length).trim() : null;
      let obs = [];
      if (!producto) {
        const antes = texto.slice(Math.max(0, m.index - 80), m.index);
        const si = /si tiene\s+([\wáéíóúñ ]+?)\s*,/i.exec(antes);
        if (si) { producto = si[1].trim(); obs.push("si tiene disponible"); }
        else continue;
      }
      const o = OBS.exec(producto);
      if (o) { obs.unshift(o[1].toLowerCase()); producto = producto.slice(0, o.index).trim(); }
      if (aprox) obs.push("cantidad aproximada");
      items.push({ producto_mencionado: producto.toLowerCase(), cantidad: cant, unidad_mencionada: UNIDADES[u.toLowerCase()], observaciones: obs.length ? obs.join(", ") : null });
    }
    const pt = 280 + Math.ceil(texto.length / 4);
    const ct = 24 + items.length * 21;
    const ce = pt * 0.00000075, cs = ct * 0.00000375;
    const urgente = /urgen|lo antes posible|hoy mismo/i.test(texto);
    return ok({
      status: "success",
      pedido: { items, urgente },
      token_metrics: {
        prompt_tokens: pt, candidates_tokens: ct, total_tokens: pt + ct,
        costo_entrada_usd: +ce.toFixed(8), costo_salida_usd: +cs.toFixed(8), costo_total_usd: +(ce + cs).toFixed(8),
      },
      model_used: "gemini-3.8-flash",
    });
  }

  function manejar(method, path, body) {
    let m;
    if (method === "GET" && path === "/salud") return ok({ estado: "ok", entorno: "desarrollo", modelo: "sin clave" });
    if (method === "POST" && path === "/consulta") return consulta(body);
    if (method === "POST" && path === "/aprobaciones") return crearAprobacion(body);
    if (method === "POST" && (m = path.match(/^\/aprobaciones\/([^/]+)$/))) return resolverAprobacion(decodeURIComponent(m[1]), body);
    if (method === "GET" && (m = path.match(/^\/pedidos\/([^/]+)$/))) return pedido(decodeURIComponent(m[1]));
    if (method === "POST" && path === "/extraer-pedido") return extraer(body);
    return err(404, "no_encontrado", "Not Found");
  }
  return { manejar };
})();

/* =====================================================================
   CLIENTE API + REGISTRO DE LLAMADAS
   ===================================================================== */
let contadorId = 0;

async function api(method, path, body, opciones = {}) {
  const reqHeaders = { Accept: "application/json" };
  if (body !== undefined) reqHeaders["Content-Type"] = "application/json";
  const entrada = {
    id: ++contadorId, ts: new Date(), method, path, body,
    url: state.base.replace(/\/$/, "") + path,
    reqHeaders, status: null, resHeaders: {}, resBody: null, ms: 0, fuente: "real", nota: null,
  };
  const t0 = performance.now();
  const simular = opciones.soloSimulado || state.modo === "simulado";

  if (!simular) {
    try {
      const resp = await fetch(entrada.url, {
        method, headers: reqHeaders, body: body !== undefined ? JSON.stringify(body) : undefined, cache: "no-store",
      });
      const tipo = resp.headers.get("content-type") || "";
      const caida = resp.headers.get("x-horeca-proxy") === "api-caida" || !tipo.includes("json");
      if (caida && state.modo === "auto") throw new Error(resp.headers.get("x-horeca-proxy") ? "La API no responde (proxy 502)" : `Respuesta no JSON (${resp.status})`);
      entrada.status = resp.status;
      resp.headers.forEach((v, k) => (entrada.resHeaders[k] = v));
      const texto = await resp.text();
      try { entrada.resBody = JSON.parse(texto); } catch { entrada.resBody = texto; }
      entrada.ms = Math.round(performance.now() - t0);
      if (!caida) marcarApi(true);
      else marcarApi(false);
      return registrar(entrada);
    } catch (e) {
      marcarApi(false);
      if (state.modo === "real") {
        entrada.status = 0;
        entrada.ms = Math.round(performance.now() - t0);
        entrada.resBody = { codigo: "red", mensaje: "No se pudo contactar la API: " + e.message };
        entrada.nota = "Fallo de red / CORS. Revisa que la API esté levantada en " + state.base;
        return registrar(entrada);
      }
      entrada.nota = `API real no disponible (${e.message}). Se respondió con el simulador.`;
    }
  }

  // ---- respuesta simulada ----
  await sleep(140 + Math.random() * 380);
  const r = Sim.manejar(method, path, body === undefined ? undefined : JSON.parse(JSON.stringify(body)));
  entrada.fuente = "sim";
  entrada.status = r.status;
  entrada.resHeaders = { "content-type": "application/json", "x-horeca-origen": "simulador-navegador" };
  entrada.resBody = r.body;
  entrada.ms = Math.round(performance.now() - t0);
  if (opciones.soloSimulado && !entrada.nota) entrada.nota = "Endpoint no expuesto en la API REST: se simula en el navegador.";
  return registrar(entrada);
}

function registrar(e) {
  state.llamadas.push(e);
  renderInspector();
  renderKpis();
  const p = $(".pulse");
  p.classList.remove("live"); void p.offsetWidth; p.classList.add("live");
  return { status: e.status, data: e.resBody, fuente: e.fuente, ms: e.ms, entrada: e };
}

function marcarApi(disponible) {
  state.apiReal = disponible;
  renderConexion();
}

/* =====================================================================
   INSPECTOR
   ===================================================================== */
const stClass = (s) => "s" + (s ? String(s)[0] : "0");

function renderInspector() {
  const filtro = $("#insp-filtro").value.trim().toLowerCase();
  const lista = state.llamadas.filter((c) => !filtro || `${c.method} ${c.path} ${c.status} ${c.fuente === "sim" ? "simulado" : "real"}`.toLowerCase().includes(filtro));
  $("#insp-count").textContent = state.llamadas.length;
  const cont = $("#insp-list");
  if (!lista.length) {
    cont.innerHTML = `<div class="empty small">${state.llamadas.length ? "Ninguna llamada coincide con el filtro." : "Cada llamada que haga la interfaz aparecerá aquí con método, URL, estado, tiempo y cuerpos."}</div>`;
  } else {
    cont.innerHTML = lista.slice().reverse().map((c) => `
      <div class="insp-row ${state.seleccion === c.id ? "sel" : ""}" data-id="${c.id}">
        <span class="hora">${hora(c.ts)}</span>
        <span class="m ${c.method.toLowerCase()}">${c.method}</span>
        <span class="url" title="${esc(c.url)}">${esc(c.path)}</span>
        <span class="st ${stClass(c.status)}">${c.status || "ERR"}</span>
        <span class="ms">${c.ms} ms <span class="src ${c.fuente}">${c.fuente === "sim" ? "sim" : "real"}</span></span>
      </div>`).join("");
  }
  renderDetalle();
  renderFeed();
}

function curlDe(c) {
  const url = c.url.startsWith("/") ? location.origin + c.url : c.url;
  let s = `curl -s -X ${c.method} "${url}"`;
  if (c.body !== undefined) s += ` \\\n  -H "Content-Type: application/json" \\\n  -d '${JSON.stringify(c.body)}'`;
  return s;
}

function renderDetalle() {
  const c = state.llamadas.find((x) => x.id === state.seleccion);
  const d = $("#insp-detail");
  if (!c) { d.innerHTML = '<div class="empty small">Selecciona una llamada para ver el detalle.</div>'; return; }
  const kv = (o) => Object.entries(o).map(([k, v]) => `<span>${esc(k)}</span><span>${esc(v)}</span>`).join("");
  d.innerHTML = `
    <div class="d-head">
      <span class="m ${c.method.toLowerCase()}">${c.method}</span>
      <span class="st ${stClass(c.status)}">${c.status || "ERR"}</span>
      <span class="src ${c.fuente}">${c.fuente === "sim" ? "Simulado" : "API real"}</span>
      <span class="d-url">${esc(c.url)}</span>
    </div>
    ${c.nota ? `<div class="d-note">ⓘ ${esc(c.nota)}</div>` : ""}
    <div class="d-sec"><h5>General</h5><div class="d-kv">${kv({ "Hora": c.ts.toLocaleString("es-CL"), "Duración": c.ms + " ms", "Origen": c.fuente === "sim" ? "Simulador en navegador" : "API FastAPI", "Estado": c.status || "sin respuesta" })}</div></div>
    <div class="d-sec"><h5>Cabeceras de la petición</h5><div class="d-kv">${kv(c.reqHeaders)}</div></div>
    <div class="d-sec"><h5>Cuerpo de la petición <button class="copy" data-copy="req">copiar</button></h5><pre class="json">${jsonHtml(c.body)}</pre></div>
    <div class="d-sec"><h5>Cabeceras de la respuesta</h5><div class="d-kv">${kv(c.resHeaders) || '<span>—</span><span></span>'}</div></div>
    <div class="d-sec"><h5>Cuerpo de la respuesta <button class="copy" data-copy="res">copiar</button></h5><pre class="json">${jsonHtml(c.resBody)}</pre></div>
    <div class="d-sec"><h5>Equivalente cURL <button class="copy" data-copy="curl">copiar</button></h5><pre class="json">${esc(curlDe(c))}</pre></div>`;
  $$(".copy", d).forEach((b) => b.addEventListener("click", (ev) => {
    ev.stopPropagation();
    const t = b.dataset.copy === "req" ? JSON.stringify(c.body, null, 2) : b.dataset.copy === "res" ? JSON.stringify(c.resBody, null, 2) : curlDe(c);
    navigator.clipboard?.writeText(t ?? "").then(() => toast("Copiado al portapapeles"), () => toast("No se pudo copiar"));
  }));
}

function renderFeed() {
  const ul = $("#feed");
  const ult = state.llamadas.slice(-7).reverse();
  if (!ult.length) return;
  ul.innerHTML = ult.map((c) => `<li><span class="m ${c.method.toLowerCase()}">${c.method}</span><code>${esc(c.path)}</code><span class="st ${stClass(c.status)}">${c.status || "ERR"}</span><span class="src ${c.fuente}">${c.fuente === "sim" ? "sim" : "real"}</span><span class="t">${c.ms} ms · ${hora(c.ts)}</span></li>`).join("");
}

function renderKpis() {
  const n = state.llamadas.length;
  const errores = state.llamadas.filter((c) => !c.status || c.status >= 400).length;
  $("#kpi-llamadas").textContent = n;
  $("#kpi-errores").textContent = `${errores} con error (4xx/5xx)`;
  $("#kpi-latencia").textContent = n ? Math.round(state.llamadas.reduce((a, c) => a + c.ms, 0) / n) + " ms" : "—";
  const pend = state.ordenes.filter((o) => o.estado === "pendiente_aprobacion").length;
  $("#kpi-pendientes").textContent = pend;
  const b = $("#badge-pendientes");
  b.hidden = !pend; b.textContent = pend;
}

function renderConexion() {
  const el = $("#conn"), t = $("#conn-text");
  el.className = "conn";
  if (state.modo === "simulado") { el.classList.add("sim"); t.textContent = "Modo simulado"; }
  else if (state.apiReal === true) { el.classList.add("real"); t.textContent = "API real conectada"; }
  else if (state.apiReal === false && state.modo === "real") { el.classList.add("err"); t.textContent = "API real no disponible"; }
  else if (state.apiReal === false) { el.classList.add("sim"); t.textContent = "API caída · usando simulador"; }
  else t.textContent = "Comprobando…";
  el.title = "URL base: " + state.base;
}

/* =====================================================================
   VISTAS
   ===================================================================== */
const VISTAS = {
  inicio: ["Panel general", "Estado del servicio y actividad reciente"],
  extractor: ["Extractor de pedidos", "Mensaje informal → orden estructurada (PedidoExtraido)"],
  asistente: ["Asistente RAG", "POST /consulta · respuestas con fuentes verificadas"],
  aprobaciones: ["Aprobaciones humanas", "POST /aprobaciones · compuerta HITL en LangGraph"],
  pedidos: ["Seguimiento de pedidos", "GET /pedidos/{id} · estado logístico"],
};

function irA(v) {
  $$(".nav-item").forEach((b) => b.classList.toggle("active", b.dataset.view === v));
  $$(".view").forEach((s) => s.classList.toggle("active", s.id === "view-" + v));
  $("#titulo-vista").textContent = VISTAS[v][0];
  $("#sub-vista").textContent = VISTAS[v][1];
  location.hash = v;
}

/* ---------- Salud ---------- */
async function comprobarSalud() {
  const r = await api("GET", "/salud");
  const k = $("#kpi-estado");
  if (r.status === 200) {
    k.textContent = r.data.estado === "ok" ? "Operativo" : r.data.estado;
    k.className = "kpi-val ok";
    $("#kpi-entorno").textContent = `entorno ${r.data.entorno} · modelo ${r.data.modelo}` + (r.fuente === "sim" ? " · simulado" : "");
  } else {
    k.textContent = r.status ? "Error " + r.status : "Sin conexión";
    k.className = "kpi-val err";
    $("#kpi-entorno").textContent = (r.data && (r.data.motivo || r.data.mensaje)) || "";
  }
}

/* ---------- Extractor ---------- */
async function extraerPedido() {
  const btn = $("#ext-btn");
  btn.disabled = true; btn.textContent = "Procesando…";
  $("#ext-out").innerHTML = '<div class="empty"><span class="typing"><span></span><span></span><span></span></span><br>Gemini está leyendo el mensaje…</div>';
  const r = await api("POST", "/extraer-pedido", { texto: $("#ext-texto").value }, { soloSimulado: true });
  btn.disabled = false; btn.textContent = "Extraer pedido";
  const out = $("#ext-out");
  if (r.status !== 200) {
    out.innerHTML = `<div class="err-box"><b>Error ${r.status} · ${esc(r.data.codigo)}</b>${esc(r.data.mensaje)}<br><span class="small">La validación preventiva frena la petición antes de gastar tokens.</span></div>`;
    return;
  }
  const { pedido, token_metrics: tm } = r.data;
  if (!pedido.items.length) {
    out.innerHTML = '<div class="empty">No se reconocieron insumos con cantidad y unidad en el mensaje.</div>';
    return;
  }
  out.innerHTML = `
    ${pedido.urgente ? '<div class="row" style="margin-bottom:10px"><span class="estado rechazada">⚡ Urgente</span><span class="muted small">detectado en el mensaje</span></div>' : ""}
    <table class="items">
      <thead><tr><th>Cant.</th><th>Unidad</th><th>Producto</th><th>Observaciones</th></tr></thead>
      <tbody>${pedido.items.map((i) => `<tr><td class="q">${String(i.cantidad).replace(".", ",")}</td><td>${esc(i.unidad_mencionada)}</td><td><b>${esc(i.producto_mencionado)}</b></td><td>${i.observaciones ? `<span class="obs">${esc(i.observaciones)}</span>` : '<span class="muted">—</span>'}</td></tr>`).join("")}</tbody>
    </table>
    <div class="metrics">
      <div class="metric"><div class="l">Tokens entrada</div><div class="v">${tm.prompt_tokens}</div></div>
      <div class="metric"><div class="l">Tokens salida</div><div class="v">${tm.candidates_tokens}</div></div>
      <div class="metric"><div class="l">Costo USD</div><div class="v">$${tm.costo_total_usd.toFixed(6)}</div></div>
      <div class="metric"><div class="l">Latencia</div><div class="v">${r.ms} ms</div></div>
    </div>
    <div class="row end">
      <button class="btn ghost sm" id="ext-ver-json">Ver JSON</button>
      <button class="btn sm" id="ext-a-oc">Crear orden de compra →</button>
    </div>`;
  $("#ext-ver-json").onclick = () => { abrirInspector(r.entrada.id); };
  $("#ext-a-oc").onclick = () => {
    const monto = pedido.items.reduce((a, i) => a + Math.round(i.cantidad * (i.unidad_mencionada === "kilo" ? 9800 : i.unidad_mencionada === "caja" ? 18500 : 14200)), 0);
    $("#oc-monto").value = monto;
    $("#oc-prov").value = "Distribuidora Don Carlos Mayorista";
    irA("aprobaciones");
    toast("Monto estimado precargado. Revisa y solicita aprobación.");
  };
}

/* ---------- Asistente ---------- */
function burbuja(tipo, html, extra = "") {
  const div = document.createElement("div");
  div.className = `msg ${tipo} ${extra}`;
  div.innerHTML = html;
  $("#chat").appendChild(div);
  $("#chat").scrollTop = $("#chat").scrollHeight;
  return div;
}

async function preguntar(texto) {
  if (!texto.trim()) return;
  burbuja("user", `<div class="bubble">${esc(texto)}</div>`);
  const typing = burbuja("bot", '<div class="bubble typing"><span></span><span></span><span></span></div>');
  const r = await api("POST", "/consulta", { pregunta: texto });
  typing.remove();
  const meta = (extra) => `<div class="meta">${extra}<span class="src ${r.fuente}">${r.fuente === "sim" ? "simulado" : "API real"}</span><span>${r.ms} ms</span><a href="#" class="ver-llamada" data-id="${r.entrada.id}">ver llamada</a></div>`;
  if (r.status !== 200) {
    const campos = r.data?.campos ? "<br>" + r.data.campos.map((c) => `<code>${esc(c.campo)}</code>: ${esc(c.problema)}`).join("<br>") : "";
    burbuja("bot", `<div class="bubble"><b>Error ${r.status || "de red"}</b> · ${esc(r.data?.mensaje || "")}${campos}</div>${meta("")}`, "blocked");
  } else {
    const d = r.data;
    const bloqueada = d.respuesta === "No puedo atender esa solicitud.";
    const sinInfo = !d.fuentes.length && !bloqueada;
    const fuentes = d.fuentes.map((f) => `<span class="fuente">📄 ${esc(f)}</span>`).join("");
    const icono = bloqueada ? "🛡️ " : sinInfo ? "🔎 " : "";
    burbuja("bot", `<div class="bubble">${icono}${esc(d.respuesta)}${bloqueada ? '<br><span class="small">Bloqueado por el filtro anti-inyección.</span>' : ""}</div>${meta(fuentes + `<span>trace <code>${esc(d.trace_id)}</code></span>`)}`, bloqueada ? "blocked" : sinInfo ? "nodata" : "");
  }
}

/* ---------- Aprobaciones ---------- */
function renderOrdenes() {
  const cont = $("#oc-lista");
  $("#oc-count").textContent = state.ordenes.length ? `${state.ordenes.length} orden(es)` : "";
  if (!state.ordenes.length) { cont.innerHTML = '<div class="empty">No hay órdenes todavía. Crea una a la izquierda.</div>'; renderKpis(); return; }
  const etiqueta = { pendiente_aprobacion: "Pendiente de aprobación", aprobada: "Aprobada · emitida", rechazada: "Rechazada" };
  cont.innerHTML = state.ordenes.slice().reverse().map((o) => `
    <div class="oc ${o.estado}">
      <div>
        <div class="row"><span class="oc-id">${esc(o.orden_id)}</span><span class="estado ${o.estado}">${etiqueta[o.estado] || o.estado}</span><span class="src ${o.fuente}">${o.fuente === "sim" ? "sim" : "real"}</span></div>
        <div class="oc-prov">${esc(o.proveedor)}</div>
        <div class="oc-meta">huella ${esc(o.huella_propuesta)} · emitida: ${o.emitida}</div>
      </div>
      <div style="text-align:right">
        <div class="oc-monto">${clp(o.monto_clp)}</div>
        ${o.estado === "pendiente_aprobacion" ? `<div class="oc-actions" style="margin-top:8px"><button class="btn danger sm" data-dec="false" data-oc="${esc(o.orden_id)}">Rechazar</button><button class="btn ok sm" data-dec="true" data-oc="${esc(o.orden_id)}">Aprobar</button></div>` : ""}
      </div>
    </div>`).join("");
  $$("[data-dec]", cont).forEach((b) => b.addEventListener("click", () => decidir(b.dataset.oc, b.dataset.dec === "true")));
  renderKpis();
}

async function crearOrden(ev) {
  ev?.preventDefault();
  const id = $("#oc-id").value.trim() || `OC-${state.sigOC}`;
  const proveedor = $("#oc-prov").value;
  const monto = Number($("#oc-monto").value);
  const r = await api("POST", "/aprobaciones", { orden_id: id, proveedor, monto_clp: Number.isFinite(monto) ? monto : 0 });
  if (r.status === 200) {
    state.ordenes = state.ordenes.filter((o) => o.orden_id !== r.data.orden_id);
    state.ordenes.push({ ...r.data, proveedor: proveedor.trim(), monto_clp: monto, fuente: r.fuente });
    const num = parseInt(id.slice(3), 10);
    if (num >= state.sigOC) state.sigOC = num + 1;
    $("#oc-id").value = ""; $("#oc-id").placeholder = `OC-${state.sigOC}`;
    renderOrdenes();
    toast(`${r.data.orden_id} en pausa esperando aprobación humana`);
  } else {
    const det = r.data?.campos ? r.data.campos.map((c) => `${c.campo}: ${c.problema}`).join(" · ") : r.data?.mensaje;
    toast(`Error ${r.status}: ${det}`);
  }
}

async function decidir(id, aprobar) {
  const r = await api("POST", `/aprobaciones/${encodeURIComponent(id)}`, { aprobar });
  const o = state.ordenes.find((x) => x.orden_id === id);
  if (r.status === 200 && o) { Object.assign(o, r.data); toast(aprobar ? `${id} aprobada y emitida ✓` : `${id} rechazada`); }
  else toast(`Error ${r.status}: ${r.data?.mensaje || ""}`);
  renderOrdenes();
}

/* ---------- Pedidos ---------- */
const PASOS = ["Pedido recibido", "Preparación en bodega", "En tránsito", "Entregado"];
async function consultarPedido(id) {
  $("#ped-id").value = id;
  const r = await api("GET", `/pedidos/${encodeURIComponent(id)}`);
  const out = $("#ped-out");
  if (r.status !== 200) {
    const campos = r.data?.campos ? "<br>" + r.data.campos.map((c) => `<code>${esc(c.campo)}</code>: ${esc(c.problema)}`).join("<br>") : "";
    out.innerHTML = `<div class="card"><div class="err-box"><b>Error ${r.status || "de red"} · ${esc(r.data?.codigo || "")}</b>${esc(r.data?.mensaje || "")}${campos}</div></div>`;
    return;
  }
  const est = sinTildes(r.data.estado.toLowerCase());
  const idx = est.includes("entregado") ? 4 : est.includes("transito") ? 2 : est.includes("prepar") ? 1 : 0;
  const frio = est.includes("frio");
  out.innerHTML = `
    <div class="card">
      <div class="ped-head"><span class="ped-id">${esc(r.data.pedido_id)}</span><span class="src ${r.fuente}">${r.fuente === "sim" ? "simulado" : "API real"} · ${r.ms} ms</span></div>
      <div class="ped-estado">${esc(r.data.estado.charAt(0).toUpperCase() + r.data.estado.slice(1))}</div>
      <div class="track">${PASOS.map((p, i) => `<div class="step ${i < idx ? "done" : i === idx ? "now" : ""}">${p}</div>`).join("")}</div>
      ${frio ? '<div class="note" style="margin:18px 0 0">❄️ Despacho con <b>cadena de frío</b> activa.</div>' : ""}
    </div>`;
}

/* =====================================================================
   INSPECTOR: controles
   ===================================================================== */
function syncBody() {
  const ins = $("#inspector");
  document.body.classList.toggle("insp-min", ins.classList.contains("min"));
  document.body.classList.toggle("insp-big", ins.classList.contains("big"));
}

function abrirInspector(id) {
  const ins = $("#inspector");
  ins.classList.remove("min");
  syncBody();
  if (id) { state.seleccion = id; renderInspector(); }
  localStorage.setItem("horeca.insp", "abierto");
  $("#insp-toggle").textContent = "▾";
}

function iniciarInspector() {
  const ins = $("#inspector");
  if (localStorage.getItem("horeca.insp") === "min") { ins.classList.add("min"); $("#insp-toggle").textContent = "▴"; }
  syncBody();
  $("#insp-bar").addEventListener("click", (e) => {
    if (e.target.closest(".insp-tools")) return;
    toggleInspector();
  });
  $("#insp-toggle").onclick = toggleInspector;
  $("#insp-size").onclick = () => { ins.classList.remove("min"); ins.classList.toggle("big"); syncBody(); };
  $("#insp-clear").onclick = () => { state.llamadas = []; state.seleccion = null; renderInspector(); renderKpis(); $("#feed").innerHTML = '<li class="muted">Registro limpio.</li>'; };
  $("#insp-filtro").addEventListener("input", renderInspector);
  $("#insp-export").onclick = () => {
    const blob = new Blob([JSON.stringify(state.llamadas, null, 2)], { type: "application/json" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = `horeca-llamadas-${new Date().toISOString().slice(0, 19).replace(/[:T]/g, "-")}.json`;
    a.click();
  };
  $("#insp-list").addEventListener("click", (e) => {
    const row = e.target.closest(".insp-row");
    if (!row) return;
    state.seleccion = Number(row.dataset.id);
    renderInspector();
  });
  document.addEventListener("keydown", (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "l") { e.preventDefault(); toggleInspector(); }
  });
}
function toggleInspector() {
  const ins = $("#inspector");
  const min = ins.classList.toggle("min");
  if (min) ins.classList.remove("big");
  $("#insp-toggle").textContent = min ? "▴" : "▾";
  localStorage.setItem("horeca.insp", min ? "min" : "abierto");
  syncBody();
}

/* =====================================================================
   ARRANQUE
   ===================================================================== */
function init() {
  $$(".nav-item").forEach((b) => b.addEventListener("click", () => irA(b.dataset.view)));
  $$("[data-goto]").forEach((b) => b.addEventListener("click", () => irA(b.dataset.goto)));
  $$("[data-open-log]").forEach((b) => b.addEventListener("click", () => abrirInspector()));
  document.addEventListener("click", (e) => {
    const a = e.target.closest(".ver-llamada");
    if (a) { e.preventDefault(); abrirInspector(Number(a.dataset.id)); }
  });

  // modo
  $$("#modo-seg button").forEach((b) => {
    b.classList.toggle("on", b.dataset.modo === state.modo);
    b.addEventListener("click", () => {
      state.modo = b.dataset.modo;
      localStorage.setItem("horeca.modo", state.modo);
      $$("#modo-seg button").forEach((x) => x.classList.toggle("on", x === b));
      state.apiReal = null; renderConexion();
      comprobarSalud();
    });
  });

  // config
  $("#cfg-url").value = state.base;
  $("#btn-config").onclick = () => { $("#config-pop").hidden = !$("#config-pop").hidden; };
  $("#cfg-guardar").onclick = () => {
    state.base = $("#cfg-url").value.trim() || DEFAULT_BASE;
    localStorage.setItem("horeca.base", state.base);
    $("#config-pop").hidden = true;
    state.apiReal = null; renderConexion();
    comprobarSalud();
  };

  $("#btn-salud").onclick = comprobarSalud;

  // extractor
  $("#ext-btn").onclick = extraerPedido;
  $$("#ext-ejemplos .chip").forEach((c) => c.addEventListener("click", () => { $("#ext-texto").value = c.dataset.txt; extraerPedido(); }));

  // asistente
  $("#chat-form").addEventListener("submit", (e) => { e.preventDefault(); const q = $("#chat-q").value; $("#chat-q").value = ""; preguntar(q); });
  $$("#chat-ejemplos .chip").forEach((c) => c.addEventListener("click", () => preguntar(c.textContent)));

  // aprobaciones
  $("#oc-id").placeholder = `OC-${state.sigOC}`;
  $("#oc-form").addEventListener("submit", crearOrden);
  $("#oc-err-formato").onclick = () => api("POST", "/aprobaciones", { orden_id: "orden-1", proveedor: "X", monto_clp: -5 }).then((r) => toast(`Error ${r.status}: ${r.data?.campos?.length || 0} campos inválidos (ver inspector)`));
  $("#oc-err-404").onclick = () => api("POST", "/aprobaciones/OC-9999", { aprobar: false }).then((r) => toast(`Error ${r.status}: ${r.data?.mensaje}`));

  // pedidos
  $("#ped-form").addEventListener("submit", (e) => { e.preventDefault(); consultarPedido($("#ped-id").value.trim()); });
  $$("[data-ped]").forEach((b) => b.addEventListener("click", () => consultarPedido(b.dataset.ped)));

  iniciarInspector();
  renderConexion();
  renderOrdenes();
  const v = location.hash.slice(1);
  if (VISTAS[v]) irA(v);
  comprobarSalud();
}

document.addEventListener("DOMContentLoaded", init);
