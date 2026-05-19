from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from app.config import settings
from app.api.routes import router
from common_pkg.database.session import init_db

app = FastAPI(
    title="7963 Auth Service",
    version="1.0.0",
    openapi_prefix="/api/v1",
)

app.include_router(router)


@app.on_event("startup")
async def startup_event():
    await init_db()


@app.get("/health")
async def health():
    return {
        "service": settings.SERVICE_NAME,
        "status": "healthy",
        "version": "1.0.0",
    }


@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    return JSONResponse(status_code=400, content={"detail": str(exc)})


@app.exception_handler(PermissionError)
async def permission_error_handler(request: Request, exc: PermissionError):
    return JSONResponse(status_code=403, content={"detail": str(exc)})
