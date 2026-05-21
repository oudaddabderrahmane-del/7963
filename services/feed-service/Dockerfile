FROM python:3.12-slim AS builder
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

FROM python:3.12-slim
WORKDIR /app
COPY --from=builder /usr/local/lib/python3.12/site-packages /usr/local/lib/python3.12/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin
COPY common_pkg /common_pkg
RUN pip install --no-cache-dir -e /common_pkg
COPY . .
EXPOSE 8005
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD python -c "import http.client; http.client.HTTPConnection('localhost', 8005).request('GET', '/health'); response=http.client.HTTPConnection('localhost', 8005).getresponse(); exit(0) if response.status == 200 else exit(1)"
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8005"]
