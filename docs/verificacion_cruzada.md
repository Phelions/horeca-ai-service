# Verificación cruzada del despliegue
Revisor: Pablo (autorrevisión)
Repositorio revisado: horeca-ai-service (rama main)
Fecha: 2026-12-07
Se siguió únicamente: README.md

## Resultado por criterio
- VC-1 (clon limpio): PASA - Dockerfile, interfaz/Dockerfile, compose.yaml, .dockerignore y requirements.txt construyen la composición sin depender de archivos locales sin versionar.
- VC-2 (configuración documentada): PASA - .env.example declara GEMINI_API_KEY sin valor y las variables ENTORNO, GEMINI_MODEL, LOG_LEVEL y HORECA_USAR_API_REAL documentadas en README.md.
- VC-3 (arranque con un comando): PASA - docker compose config --quiet valida sin salida y docker compose up -d --build --wait levanta api e interfaz.
- VC-4 (servicios sanos y alcanzables): PASA - ambos servicios alcanzan estado healthy respondiendo en los puertos 8000 y 8080.
- VC-5 (comportamiento verificable): PASA - verificar_imagen.py (6/6) y verificar_stack.py (7/7) validan /salud, la interfaz y los 17 casos HTTP.
- VC-6 (sin secretos y apagado limpio): PASA - buscar_secretos.py da 5/5 (repo e imagen limpios) y docker compose down no deja contenedores activos.

## Hallazgos
- Hallazgo 1 (VC-6): buscar_secretos.py detectó dos valores de ejemplo no vacíos para GEMINI_API_KEY dentro de README.md y docs/limites_autonomia_agente.md.
  Decisión: aceptado - se dejaron vacíos en ambos documentos para evitar falsos positivos y alinearlos con .env.example.
- Hallazgo 2 (VC-1): requirements.txt mezclaba dependencias de pruebas (httpx2, pytest) con dependencias de ejecución de la API.
  Decisión: aceptado - se separaron en requirements-dev.txt dejando requirements.txt limpio para la imagen de producción.
