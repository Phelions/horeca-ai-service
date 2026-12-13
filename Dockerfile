FROM python:3.14.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY servicio/ servicio/
COPY indexar_corpus.py logging_rag.py grafo_supervision.py registro_prompts.py registro_rag.py recuperacion.py evaluacion_recuperacion.py servicio_rag.py ./

RUN useradd --create-home --uid 10001 app \
    && mkdir -p /app/vectorstore \
    && chown app:app /app/vectorstore
USER app

EXPOSE 8000

HEALTHCHECK --interval=5s --timeout=3s --retries=3 \
  CMD python -c "import urllib.request as u; u.urlopen('http://127.0.0.1:8000/salud')"

CMD ["uvicorn", "servicio.main:app", "--host", "0.0.0.0", "--port", "8000"]
