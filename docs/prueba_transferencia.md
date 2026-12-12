# Prueba de transferencia

Fecha: 2026-12-12
Lector: Par revisor del curso (Windows 11 / WSL)
Meta: llegar a la primera respuesta en 30 minutos o menos y sin preguntas.
Huella del registro: 19cac9aefab5

## Pasadas

| Pasada | Minutos | Preguntas al autor | Resultado |
|--------|---------|--------------------|-----------|
| 1 | 34 | 2 | no cumple |
| 2 | 19 | 0 | cumple |

## Observaciones

| ID | Pasada | Momento | Que paso | Causa | Arreglo | Estado |
|----|--------|---------|----------|-------|---------|--------|
| T-01 | 1 | usar la API | Probo /pedidos/PED-1003 y recibio 404 porque no sabia que pedidos simulados existen. | documentacion | Tabla de pedidos existentes en docs/api.md y mencion explicita en README.md. | resuelta |
| T-02 | 1 | usar la API | No distinguia que significa cada campo devuelto por GET /salud. | documentacion | Tabla con el significado de cada campo de /salud en docs/api.md. | resuelta |
| T-03 | 1 | usar la API | En Windows PowerShell, curl no interpreto el cuerpo JSON con comillas simples. | entorno | Ejemplo equivalente en Python junto a cada curl en docs/api.md. | resuelta |
| T-04 | 1 | probar un error | Arranco con HORECA_USAR_API_REAL=true sin clave, recibio 503 y no aparecia en docs/api.md. | documentacion | El 503 se declara en /salud y /consulta con los ejemplos E-08 y E-09. | resuelta |
| T-05 | 1 | hacer preguntas | Pregunto "return policy" en ingles y el servicio no encontro respuesta. | producto | Se declara como limitacion: el modo simulado solo reconoce palabras clave en espanol. | declarada |
| T-06 | 1 | hacer preguntas | Pregunto "Cuanto tarda mi pedido?" y no hubo respuesta porque "pedido" no es palabra clave. | producto | Se declara como limitacion: la recuperacion simulada no entiende sinonimos. | declarada |
