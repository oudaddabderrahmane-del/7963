import time
import traceback
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from prometheus_client import Counter, Histogram
from common_pkg.app.security.errors import APIError

request_counter = Counter("http_requests_total", "Total HTTP requests", ["method", "endpoint", "status"])
request_duration = Histogram("http_request_duration_seconds", "Request duration", ["method", "endpoint"])
error_counter = Counter("http_errors_total", "Total HTTP errors", ["error_code"])

def add_global_middleware(app: FastAPI):
    @app.middleware("http")
    async def metrics_middleware(request: Request, call_next):
        start = time.time()
        response = await call_next(request)
        duration = time.time() - start
        request_counter.labels(request.method, request.url.path, response.status_code).inc()
        request_duration.labels(request.method, request.url.path).observe(duration)
        return response

    @app.exception_handler(APIError)
    async def api_error_handler(request: Request, exc: APIError):
        error_counter.labels(exc.error_code or "UNKNOWN").inc()
        return JSONResponse(
            status_code=exc.status_code,
            content={"success": False, "data": None, "error": exc.error_code, "message": exc.message, "details": exc.details},
        )

    @app.exception_handler(Exception)
    async def global_error_handler(request: Request, exc: Exception):
        error_counter.labels("INTERNAL").inc()
        return JSONResponse(
            status_code=500,
            content={"success": False, "data": None, "error": "INTERNAL_ERROR", "message": "An unexpected error occurred"},
        )
