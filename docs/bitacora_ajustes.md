# Bitácora de ajustes

| Iteración | Qué falló | Palanca | Cambio | Antes | Después | Decisión |
|---|---|---|---|---|---|---|
| 1 | E-04 y E-05: preguntas con "cotización", "catálogo" y "aprobación" con tilde no recuperan contexto | configuración (palabras clave) | agregar variantes con tilde `"cotización"`, `"catálogo"` y `"aprobación"` en `servicio/cadena.py` | 9 de 12 | 11 de 12 | conservar |
| 2 | E-07: pregunta compuesta sobre reintentos y riesgo alto devolvía solo el primer fragmento | prompt (instrucción) | exigir `"todo el contexto"` en `INSTRUCCION` de `servicio/cadena.py` | 11 de 12 | 12 de 12 | conservar |
| 3 | E-09: `"¿Dónde está mi pedido PED-1001?"` respondía sin contexto confiable | configuración (palabras clave) | agregar `"pedido"` a palabras clave de riesgo alto en `servicio/cadena.py` | 12 de 12 | 10 de 12 | descartar |
| 4 | E-14 (control): `"presupuestar insumos mayoristas"` no encontraba el fragmento de cotizaciones | configuración (palabras clave) | agregar raíz `"presupuest"` al fragmento de cotizaciones en `servicio/cadena.py` | 13 de 14 | 14 de 14 | conservar |
