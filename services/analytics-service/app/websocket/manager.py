import asyncio
import json
import logging
from typing import Any
from fastapi import WebSocket

logger = logging.getLogger(__name__)


class AnalyticsWebSocketManager:
    def __init__(self, redis_client: Any | None = None) -> None:
        self._connections: dict[str, set[WebSocket]] = {}
        self._stream_connections: dict[str, set[WebSocket]] = {}
        self.redis = redis_client
        self._pubsub = None

    async def connect(self, websocket: WebSocket, user_id: str) -> None:
        await websocket.accept()
        if user_id not in self._connections:
            self._connections[user_id] = set()
        self._connections[user_id].add(websocket)
        logger.info(f"WebSocket connected for user {user_id}")

    def disconnect(self, websocket: WebSocket, user_id: str) -> None:
        if user_id in self._connections:
            self._connections[user_id].discard(websocket)
            if not self._connections[user_id]:
                del self._connections[user_id]
        for stream_id in list(self._stream_connections.keys()):
            self._stream_connections[stream_id].discard(websocket)
            if not self._stream_connections[stream_id]:
                del self._stream_connections[stream_id]
        logger.info(f"WebSocket disconnected for user {user_id}")

    async def broadcast_to_user(self, user_id: str, data: dict[str, Any]) -> None:
        if user_id not in self._connections:
            return
        message = json.dumps(data, default=str)
        dead: list[WebSocket] = []
        for ws in self._connections[user_id]:
            try:
                await ws.send_text(message)
            except Exception:
                dead.append(ws)
        for ws in dead:
            self.disconnect(ws, user_id)
        if self.redis:
            try:
                await self.redis.publish(f"analytics:user:{user_id}", message)
            except Exception:
                pass

    async def broadcast_live_update(self, stream_id: str, data: dict[str, Any]) -> None:
        message = json.dumps(data, default=str)
        if stream_id in self._stream_connections:
            dead: list[WebSocket] = []
            for ws in self._stream_connections[stream_id]:
                try:
                    await ws.send_text(message)
                except Exception:
                    dead.append(ws)
            for ws in dead:
                self._stream_connections[stream_id].discard(ws)
        if self.redis:
            try:
                await self.redis.publish(f"analytics:stream:{stream_id}", message)
            except Exception:
                pass

    async def subscribe_stream(self, websocket: WebSocket, stream_id: str) -> None:
        if stream_id not in self._stream_connections:
            self._stream_connections[stream_id] = set()
        self._stream_connections[stream_id].add(websocket)

    async def start_ping_pong(self, websocket: WebSocket) -> None:
        try:
            while True:
                await asyncio.sleep(30)
                try:
                    await websocket.send_json({"type": "ping"})
                except Exception:
                    break
        except asyncio.CancelledError:
            pass

    async def listen_redis_pubsub(self, channel: str) -> None:
        if not self.redis:
            return
        try:
            pubsub = self.redis.pubsub()
            await pubsub.subscribe(channel)
            while True:
                message = await pubsub.get_message(ignore_subscribe_messages=True, timeout=1.0)
                if message and message.get("type") == "message":
                    data = json.loads(message["data"])
                    channel_name = message["channel"]
                    if isinstance(channel_name, bytes):
                        channel_name = channel_name.decode()
                    if channel_name.startswith("analytics:user:"):
                        user_id = channel_name.split(":")[-1]
                        await self.broadcast_to_user(user_id, data)
                    elif channel_name.startswith("analytics:stream:"):
                        stream_id = channel_name.split(":")[-1]
                        await self.broadcast_live_update(stream_id, data)
        except asyncio.CancelledError:
            pass
        except Exception as e:
            logger.error(f"Redis pubsub error: {e}")
