FROM python:3.12-slim AS builder

WORKDIR /build

COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

FROM python:3.12-slim

RUN groupadd -r analytics && useradd -r -g analytics -d /app -s /sbin/nologin analytics

WORKDIR /app

COPY --from=builder /root/.local /usr/local
COPY common_pkg /common_pkg
RUN pip install --no-cache-dir -e /common_pkg

COPY --chown=analytics:analytics __init__.py .
COPY --chown=analytics:analytics app/ app/

RUN mkdir -p /app/data && chown -R analytics:analytics /app/data

USER analytics

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=10s --start-period=15s --retries=3 \
    CMD python -c "import http.client; conn = http.client.HTTPConnection('localhost:8000'); conn.request('GET', '/health'); resp = conn.getresponse(); exit(0) if resp.status == 200 else exit(1)"

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]
