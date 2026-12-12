# Diario de fricción — HORECA AI Service

Proyecto revisado: `horeca-ai-service` (versión previa a la documentación técnica unificada de la Unidad 3.6).
Cada fila registra un momento en que una persona nueva se detuvo o tuvo que adivinar.

| Nº | Qué pasó | Qué faltaba | Sección |
|----|----------|-------------|---------|
| 1 | La raíz del proyecto tiene decenas de scripts y ninguna guía inicial de qué contiene cada carpeta. | Qué hay en cada carpeta principal. | Estructura |
| 2 | El arranque solo indicaba Docker Compose sin precisar la versión exacta de Python de la imagen ni los puertos. | Lo que hay que tener antes de empezar. | Requisitos |
| 3 | En un entorno limpio, pytest indicó que no estaba instalado en el sistema. | Los pasos de creación y activación del entorno virtual. | Instalación |
| 4 | Existen dos archivos de requisitos (`requirements.txt` y `requirements-dev.txt`) y no se indicaba cuál usar para desarrollo. | Qué archivo instalar y para qué. | Instalación |
| 5 | Sin Docker no quedaba claro cómo levantar la API directamente. | El comando `uvicorn` para arrancar sin contenedor. | Cómo arrancar |
| 6 | `/salud` respondió `"sin clave"` y no se explicaba si era un error o el estado normal offline. | Qué debe verse cuando todo funciona bien. | Cómo comprobar |
| 7 | `.env.example` es un archivo oculto y cada variable debía marcarse explícitamente como secreto o configuración. | Lista completa de variables, tipo y valor por omisión. | Configuración |
| 8 | No era obvio qué cuerpo JSON enviar a `POST /consulta` ni sus restricciones de longitud. | Las operaciones principales y el contrato de entrada. | Descripción |
| 9 | `GET /pedidos/1001` devolvió 422 sin que la documentación inicial mostrara el formato `PED-0000`. | El formato exigido del identificador. | Descripción |
| 10 | Una consulta con la palabra `"costo"` fuera de contexto recuperó el fragmento de tokens. | Lo que se sabe que el modo simulado no hace bien. | Limitaciones |
| 11 | Las respuestas en modo por omisión provienen de `ModeloSimulado` y no quedaba clara la razón técnica. | Por qué se eligió ese diseño y qué se descartó. | Decisiones |
| 12 | Con el puerto 8000 ocupado, el servidor falla al enlazar la dirección. | Qué hacer cuando el puerto ya está en uso. | Problemas frecuentes |
