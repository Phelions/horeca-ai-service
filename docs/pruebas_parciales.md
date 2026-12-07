# Plan de pruebas parciales — HORECA AI Service

| Componente | Entrada | Salida | Doble | Archivo | Defecto introducido | Detectado |
|---|---|---|---|---|---|---|
| recuperar | pregunta (texto) | lista de `{fuente, texto}` | ninguno | tests/parciales/test_recuperar.py | clave `"texto"` renombrada a `"contenido"` | sí |
| construir_prompt | pregunta y fragmentos | texto del prompt | fragmentos escritos a mano | tests/parciales/test_prompt.py | el prompt pierde `{contexto}` | sí |
| generar (modelo) | texto del prompt | texto de la respuesta | modelo simulado | tests/parciales/test_modelo.py | devuelve un diccionario en lugar de un texto | sí |
| empaquetar | texto y fragmentos | pareja `(texto, fuentes sin repetir)` | fragmentos escritos a mano | tests/parciales/test_empaquetar.py | repite las fuentes | sí |
| configuración | variables de entorno | entorno, clave, estado del modelo | monkeypatch con valores falsos | tests/parciales/test_config.py | pedir la clave sin ella ya no falla | sí |
| estado de pedidos | identificador de pedido | texto o `None` | ninguno: datos simulados | tests/parciales/test_pedidos.py | un pedido inexistente devuelve `"desconocido"` | sí |
