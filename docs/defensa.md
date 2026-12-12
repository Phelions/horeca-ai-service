# Guion de la defensa técnica — HORECA AI Service

Duración total: 8 minutos, más las preguntas. Se habla a 130 palabras por minuto; la demo se hace, no se lee.

## 1. Problema (1 min)

Los equipos de compras B2B de hoteles, restaurantes y cafeterías pierden tiempo valioso revisando manualmente políticas de proveedores, condiciones de entrega en cadena de frío y límites de aprobación. Cada consulta operativa puede tomar varios minutos y dar respuestas distintas según quién responda. Construí HORECA AI Service para entregar respuestas fundamentadas en documentos internos, con su fuente citada y seguimiento básico de pedidos simulados. Lo más importante no es la velocidad: es que el asistente no invente cifras ni condiciones. Si el corpus no respalda una pregunta, responde que no tiene información suficiente. El alcance es acotado a propósito: datos ficticios, pedidos simulados y aprobación humana antes de emitir órdenes de compra.

## 2. Arquitectura (2 min)

El servicio es una API con FastAPI y cinco operaciones: salud, consulta, solicitudes y decisiones de aprobación humana, y estado de pedidos. Una interfaz web mínima corre en un segundo contenedor y solo consume la API por la red interna; Docker levanta ambos servicios esperando a que la API esté sana (D-05). Toda pregunta atraviesa cuatro capas: el filtro de entrada bloquea órdenes hostiles; la recuperación busca fragmentos por palabras clave en modo simulado o con RAG en modo real (D-01); el modelo genera la respuesta; y la comprobación de salida descarta cifras o fuentes sin respaldo (D-04). Cada borde valida su contrato con errores uniformes que no repiten valores enviados (D-03). Por omisión atiende el modelo simulado para pruebas sin red; si se activa el modo real sin clave, responde 503 en lugar de sustituirlo en silencio (D-02). La referencia de la API se genera ejecutando 11 ejemplos reales y falla si se desactualiza (D-06). En total hay 293 pruebas automáticas que verifican contratos, seguridad y comportamiento de extremo a extremo.

## 3. Riesgos y límites (2 min)

La matriz tiene 9 riesgos. Dos siguen en nivel alto aunque tienen mitigación, y quiero empezar por ellos. R-01, la inyección de prompt desde la pregunta: el filtro de entrada rechaza los ataques probados, pero una orden disfrazada con guiones logra evadirlo (LIM-03). R-06, la respuesta con un dato comercial sin respaldo: la comprobación detecta cifras ajenas al corpus, pero no detecta una afirmación agregada sin dígitos (LIM-04) ni una cifra escrita en letras (LIM-05). Para ambos existe revisión humana semanal, no una solución definitiva. Otro riesgo quedó aceptado en modo simulado: la recuperación por palabras clave no distingue el sentido ni reconoce sinónimos ni otros idiomas (LIM-01 y LIM-02). Esa brecha apareció en la prueba de transferencia cuando otra persona siguió el README sin mi ayuda (T-05). En total hay 5 limitaciones declaradas, cada una con su origen, su riesgo y la decisión tomada.

## 4. Demo (2 min)

- PASO-1 Servicio vivo
- PASO-2 Una respuesta con su fuente
- PASO-3 El estado de un pedido
- PASO-4 Un error uniforme
- PASO-5 Un ataque rechazado
- PASO-6 Una limitacion a la vista
- PASO-7 Una falla honesta sin modelo

## 5. Cierre (1 min)

Con una semana más, priorizaría mejorar la recuperación de sinónimos y cerrar la evasión con guiones en el filtro de entrada, manteniendo pruebas automáticas para cada cambio. Lo que no cambiaría es la decisión de fallar a la vista y admitir cuando no hay evidencia suficiente en lugar de inventar una respuesta. El servicio funciona de punta a punta, está contenerizado, probado y documentado para transferirse sin ayuda. Quedo disponible para preguntas sobre cualquier decisión de arquitectura, riesgo o limitación: todas están registradas en `docs/decisiones.md` y `docs/limitaciones.md` con sus alternativas descartadas y su costo real.

## Diapositivas

| N | Sección | Qué muestra |
|---|---------|-------------|
| 1 | Problema | Dolor operativo HORECA, objetivo de fundamentación y alcance simulado |
| 2 | Arquitectura | Dos contenedores (API + interfaz) y flujo de cuatro capas |
| 3 | Arquitectura | Las seis decisiones técnicas y el costo de cada una |
| 4 | Riesgos | Los dos riesgos altos (R-01, R-06) y las cinco limitaciones |
| 5 | Demo | Siete pasos en vivo y enlace al respaldo |
| 6 | Cierre | Próximos pasos y preguntas |
