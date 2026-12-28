FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8000 \
    SOLOVC_DB_PATH=/var/data/solovc.db \
    SOLOVC_SEED_DB_PATH=/app/seed/solovc.db

WORKDIR /app

RUN useradd --create-home --shell /bin/bash appuser \
    && mkdir -p /var/data /app/seed \
    && chown -R appuser:appuser /var/data /app

COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

COPY backend /app/backend
COPY frontend /app/frontend
COPY data/solovc.db /app/seed/solovc.db

RUN chown -R appuser:appuser /app /var/data
USER appuser

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD python3 -c "import os, urllib.request; urllib.request.urlopen(f'http://127.0.0.1:{os.getenv(\"PORT\", \"8000\")}/api/health', timeout=3)" || exit 1

CMD ["sh", "-c", "uvicorn backend.main:app --host 0.0.0.0 --port ${PORT:-8000} --workers 1"]
