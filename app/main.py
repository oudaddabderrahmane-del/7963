import asyncio
import logging
import time
from contextlib import asynccontextmanager
from typing import AsyncGenerator

import uvicorn
from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp

from app.config import settings
from app.core.database import db as db_manager
from app.core.redis_manager import redis_manager
from app.core.elasticsearch_manager import es_manager
from app.core.pickle_engine import pickle_engine
from app.core.vector_store import vector_store, embedding_service
from app.core.async_pipeline import pipeline, batch_processor
from app.utils.compression import ORJSONResponse

logger = logging.getLogger("7963")


class PerformanceMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next) -> Response:
        start = time.time()
        response = await call_next(request)
        elapsed = (time.time() - start) * 1000
        response.headers["X-Response-Time"] = f"{elapsed:.2f}ms"
        if elapsed > 1000:
            logger.warning(f"Slow request: {request.method} {request.url.path} - {elapsed:.0f}ms")
        return response


async def init_services():
    logger.info(f"Starting {settings.app_name} v{settings.app_version}")
    await db_manager.initialize()
    await redis_manager.initialize()
    await es_manager.initialize()
    await pickle_engine.initialize()
    await vector_store.initialize()
    await embedding_service.initialize()
    await pipeline.start()
    logger.info("All services initialized")


async def shutdown_services():
    logger.info("Shutting down services...")
    await pipeline.stop()
    await pickle_engine.shutdown()
    await es_manager.shutdown()
    await redis_manager.shutdown()
    await db_manager.shutdown()
    await vector_store.shutdown()
    logger.info("All services shut down")


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator:
    await init_services()
    yield
    await shutdown_services()


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Enterprise Big Data Platform - Vehicles, Motorcycles, Products, Tracks, Livestreams, Videos, Telemetry, AI, Social, Projects, News",
    docs_url="/docs" if not settings.is_production else None,
    redoc_url="/redoc" if not settings.is_production else None,
    openapi_url="/openapi.json" if not settings.is_production else None,
    lifespan=lifespan,
    default_response_class=ORJSONResponse,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Response-Time", "X-Cache-Hit"],
)

app.add_middleware(GZipMiddleware, minimum_size=1024)
app.add_middleware(PerformanceMiddleware)

if settings.allowed_hosts != ["*"]:
    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=settings.allowed_hosts,
    )


@app.get("/")
async def root():
    return {
        "app": settings.app_name,
        "version": settings.app_version,
        "environment": settings.environment,
        "status": "operational",
    }


@app.get("/health")
async def health():
    checks = {
        "status": "healthy",
        "services": {},
    }

    try:
        await redis_manager._redis.ping()
        checks["services"]["redis"] = "healthy"
    except Exception as e:
        checks["services"]["redis"] = f"unhealthy: {e}"
        checks["status"] = "degraded"

    try:
        await es_manager.client.ping()
        checks["services"]["elasticsearch"] = "healthy"
    except Exception as e:
        checks["services"]["elasticsearch"] = f"unhealthy: {e}"
        checks["status"] = "degraded"

    try:
        checks["services"]["pickle_engine"] = "healthy"
    except Exception as e:
        checks["services"]["pickle_engine"] = f"unhealthy: {e}"
        checks["status"] = "degraded"

    return checks


# ── WebSocket Endpoints ──────────────────────────────────────────
import json
from fastapi import WebSocket, WebSocketDisconnect


class ConnectionManager:
    def __init__(self):
        self.active_connections: dict[str, list[WebSocket]] = {}

    async def connect(self, channel: str, websocket: WebSocket):
        await websocket.accept()
        if channel not in self.active_connections:
            self.active_connections[channel] = []
        self.active_connections[channel].append(websocket)

    def disconnect(self, channel: str, websocket: WebSocket):
        if channel in self.active_connections:
            self.active_connections[channel].remove(websocket)
            if not self.active_connections[channel]:
                del self.active_connections[channel]

    async def broadcast(self, channel: str, message: dict):
        if channel in self.active_connections:
            for connection in self.active_connections[channel]:
                try:
                    await connection.send_json(message)
                except Exception:
                    pass


manager = ConnectionManager()


@app.websocket("/ws/chat/{conversation_id}")
async def chat_websocket(websocket: WebSocket, conversation_id: str):
    await manager.connect(f"chat:{conversation_id}", websocket)
    try:
        while True:
            data = await websocket.receive_text()
            msg = json.loads(data)
            await manager.broadcast(f"chat:{conversation_id}", {
                "type": "message",
                "conversation_id": conversation_id,
                "sender_id": msg.get("sender_id"),
                "content": msg.get("content"),
                "message_type": msg.get("message_type", "text"),
            })
    except WebSocketDisconnect:
        manager.disconnect(f"chat:{conversation_id}", websocket)


@app.websocket("/ws/telemetry/{session_id}")
async def telemetry_websocket(websocket: WebSocket, session_id: str):
    await manager.connect(f"telemetry:{session_id}", websocket)
    try:
        while True:
            data = await websocket.receive_text()
            point = json.loads(data)
            await manager.broadcast(f"telemetry:{session_id}", {
                "type": "telemetry",
                "session_id": session_id,
                "data": point,
            })
    except WebSocketDisconnect:
        manager.disconnect(f"telemetry:{session_id}", websocket)


from app.api import (vehicles, motorcycles, products, tracks,
                      livestreams, videos, telemetry,
                      recommendations, social, projects, news,
                      search, admin, auth, riders, companies,
                      chat, recruitment, sponsorship, rankings,
                      live, ai, identity, media,
                      live_engine, feed_intelligence,
                      notifications, monetization, moderation, cdn)

app.include_router(vehicles.router)
app.include_router(motorcycles.router)
app.include_router(products.router)
app.include_router(tracks.router)
app.include_router(livestreams.router)
app.include_router(videos.router)
app.include_router(telemetry.router)
app.include_router(recommendations.router)
app.include_router(social.router)
app.include_router(projects.router)
app.include_router(news.router)
app.include_router(search.router)
app.include_router(admin.router)

app.include_router(auth.router)
app.include_router(riders.router)
app.include_router(companies.router)
app.include_router(chat.router)
app.include_router(recruitment.router)
app.include_router(sponsorship.router)
app.include_router(rankings.router)
app.include_router(live.router)
app.include_router(ai.router)

app.include_router(identity.router)
app.include_router(media.router)
app.include_router(live_engine.router)
app.include_router(feed_intelligence.router)

app.include_router(notifications.router)
app.include_router(monetization.router)
app.include_router(moderation.router)
app.include_router(cdn.router)


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        workers=settings.workers,
        log_level=settings.log_level.lower(),
        http="httptools",
        loop="uvloop",
        limit_max_requests=100000,
        timeout_keep_alive=30,
    )
