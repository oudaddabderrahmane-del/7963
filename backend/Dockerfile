FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    postgresql-client \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY common_pkg /common_pkg
RUN pip install --no-cache-dir -e /common_pkg

COPY backend/fastapi .

ENV USE_SQLITE=false
ENV PYTHONPATH=/app

HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
  CMD python -c "import http.client; conn=http.client.HTTPConnection('localhost', 8000); conn.request('GET', '/api/v1/health'); resp=conn.getresponse(); exit(0) if resp.status==else exit(1)"

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]
