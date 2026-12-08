# Shield AI gateway — lab image. Not production-hardened.
FROM python:3.12-slim

ARG WITH_OTEL=0
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONUTF8=1 \
    LLM_PROVIDER=mock LOG_PATH=/app/logs/audit.jsonl FURNITURE_DB_PATH=/app/data/furniture.db

WORKDIR /app
COPY requirements.txt requirements-otel.txt ./
RUN pip install --no-cache-dir -r requirements.txt \
 && if [ "$WITH_OTEL" = "1" ]; then pip install --no-cache-dir -r requirements-otel.txt; fi

COPY app ./app
COPY datasets/furniture ./datasets/furniture
COPY scripts/build_furniture_db.py ./scripts/build_furniture_db.py

RUN useradd --create-home --uid 10001 shield \
 && mkdir -p /app/logs /app/data \
 && python scripts/build_furniture_db.py \
 && chown -R shield:shield /app/logs /app/data
USER shield

EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=4).status == 200 else 1)"
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
