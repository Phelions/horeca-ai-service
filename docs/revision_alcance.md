# Revisión del alcance
Revisor: Pablo (autorrevisión)
Fecha: 2026-12-07

- Hallazgo 1 (criterio 4): CA-03 exige "fuentes" vacía ante preguntas fuera del corpus, pero hoy el recuperador siempre devuelve k fragmentos y la lista nunca queda vacía.
  Decisión: aceptado. Cambio: H2 incluye ahora un umbral de relevancia explícito y se comprueba con CA-03.

- Hallazgo 2 (criterio 1): Las cifras de la sección 1 (120 consultas y 10 minutos) no explicaban de dónde salían.
  Decisión: aceptado. Cambio: ambas quedan declaradas como estimación y la de 120 consultas muestra su razonamiento (4 ejecutivos con cerca de 30 consultas cada uno).

- Hallazgo 3 (criterio 2): RF-06 (interfaz web) aparece como deseable, pero el programa no incluye una unidad de frontend y su costo (18 h con novedad) supera el margen sobrante.
  Decisión: aplazado. Se vuelve a evaluar al terminar H4 con las 1.5 h que sobran del tope; si no alcanzan, pasa a fuera de alcance.

Acierto: los RNF reutilizan cifras ya medidas en el Módulo 2 (latencia real cercana a 7.3 s, recall@3 de 1.00 y logs con huella), así que cada criterio se comprueba con evidencia existente.
