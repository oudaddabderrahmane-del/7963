FROM python:3.12-slim AS builder
WORKDIR /app
COPY common/ /app/common/
RUN pip install /app/common/
COPY company-service/requirements.txt /app/
RUN pip install --no-cache-dir -r /app/requirements.txt

FROM python:3.12-slim AS runner
WORKDIR /app
COPY --from=builder /usr/local/lib/python3.12/site-packages /usr/local/lib/python3.12/site-packages
COPY common_pkg /common_pkg
RUN pip install --no-cache-dir -e /common_pkg
COPY company-service/ /app/
EXPOSE 8004
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8004/health')" || exit 1
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8004"]
