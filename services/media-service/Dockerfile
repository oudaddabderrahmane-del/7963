FROM python:3.12-slim AS builder

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libffi-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY services/media-service/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

FROM python:3.12-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    curl \
    && rm -rf /var/lib/apt/lists/*

RUN addgroup --system --gid 1001 media && \
    adduser --system --uid 1001 media

WORKDIR /app

COPY --from=builder /usr/local/lib/python3.12/site-packages /usr/local/lib/python3.12/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin
COPY common_pkg /common_pkg
RUN pip install --no-cache-dir -e /common_pkg
COPY services/media-service/ .

RUN mkdir -p /tmp/uploads /tmp/live && chown -R media:media /tmp/uploads /tmp/live

USER media

EXPOSE 8007

HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD python -c "import http.client; conn=http.client.HTTPConnection('localhost', 8007); conn.request('GET', '/health'); resp=conn.getresponse(); exit(0) if resp.status==200 else exit(1)"

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8007", "--workers", "4"]
