from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from common_pkg.database.session import init_db
from common_pkg.monitoring.metrics import REQUESTS_TOTAL, REQUEST_DURATION
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST

from app.api.routes import router
from app.config import settings
from common_pkg.security.middleware import add_global_middleware


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(
    title=settings.SERVICE_NAME,
    version=settings.SERVICE_VERSION,
    lifespan=lifespan,
)

app.include_router(router)
add_global_middleware(app)


@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    import time
    method = request.method
    path = request.url.path
    start = time.time()
    response = await call_next(request)
    duration = time.time() - start
    REQUESTS_TOTAL.labels(service=settings.SERVICE_NAME, method=method, endpoint=path, status=response.status_code).inc()
    REQUEST_DURATION.labels(service=settings.SERVICE_NAME, method=method, endpoint=path).observe(duration)
    return response


@app.get("/health")
async def health():
    return {"status": "healthy", "service": settings.SERVICE_NAME}


@app.get("/metrics")
async def metrics():
    return JSONResponse(content=generate_latest().decode(), media_type=CONTENT_TYPE_LATEST)
