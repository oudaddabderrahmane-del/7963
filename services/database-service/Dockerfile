FROM python:3.12-slim AS builder
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

FROM python:3.12-slim
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*
COPY --from=builder /usr/local/lib/python3.12/site-packages /usr/local/lib/python3.12/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin
COPY common_pkg /common_pkg
RUN pip install --no-cache-dir -e /common_pkg
COPY . .
EXPOSE 8013
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD python -c "import http.client; http.client.HTTPConnection('localhost', 8013).request('GET', '/health'); response=http.client.HTTPConnection('localhost', 8013).getresponse(); exit(0) if response.status == 200 else exit(1)"
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8013"]
