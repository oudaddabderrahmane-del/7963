from fastapi import FastAPI
from prometheus_client import make_asgi_app
from common_pkg.config import settings
from common_pkg.database.session import init_db
from app.api.routes import router

app = FastAPI(title="7963 Company Service")

app.include_router(router)


@app.on_event("startup")
async def startup():
    await init_db()


@app.get("/health")
async def health():
    return {"status": "ok", "service": settings.SERVICE_NAME}


metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)
