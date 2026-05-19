from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from prometheus_client import make_asgi_app
from common_pkg.app.database.session import init_db
from app.api import profiles, videos, live, chat


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(
    title="7963 Social Service",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/metrics", make_asgi_app())

app.include_router(profiles.router)
app.include_router(videos.router)
app.include_router(live.router)
app.include_router(chat.router)


@app.get("/health")
async def health():
    return {"service": "social-service", "status": "healthy"}
