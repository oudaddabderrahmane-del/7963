import asyncio
import json
import logging
from datetime import datetime

from fastapi import WebSocket, WebSocketDisconnect

from app.models.live import LiveStream
from app.services.live_stream_service import update_viewer_count

logger = logging.getLogger(__name__)


class ConnectionManager:
    def __init__(self):
        self.active_connections: dict[str, set[WebSocket]] = {}
        self.viewer_counts: dict[str, int] = {}
        self.user_channels: dict[str, str] = {}

    async def connect(self, websocket: WebSocket, stream_id: str, user_id: str | None = None):
        await websocket.accept()
        if stream_id not in self.active_connections:
            self.active_connections[stream_id] = set()
        self.active_connections[stream_id].add(websocket)
        self.viewer_counts[stream_id] = len(self.active_connections[stream_id])
        if user_id:
            self.user_channels[user_id] = stream_id
        await self.broadcast_viewer_count(stream_id)

    async def disconnect(self, websocket: WebSocket, stream_id: str, user_id: str | None = None):
        if stream_id in self.active_connections:
            self.active_connections[stream_id].discard(websocket)
            if len(self.active_connections[stream_id]) == 0:
                del self.active_connections[stream_id]
            else:
                self.viewer_counts[stream_id] = len(self.active_connections[stream_id])
        if user_id and user_id in self.user_channels:
            del self.user_channels[user_id]
        await self.broadcast_viewer_count(stream_id)

    async def broadcast(self, stream_id: str, message: dict):
        if stream_id not in self.active_connections:
            return
        disconnected = set()
        payload = json.dumps(message)
        for conn in self.active_connections[stream_id]:
            try:
                await conn.send_text(payload)
            except Exception:
                disconnected.add(conn)
        for conn in disconnected:
            await self.disconnect(conn, stream_id)

    async def broadcast_viewer_count(self, stream_id: str):
        count = self.viewer_counts.get(stream_id, 0)
        await self.broadcast(stream_id, {"type": "viewer_count", "count": count})

    async def send_live_event(self, stream_id: str, event_type: str, data: dict):
        await self.broadcast(stream_id, {
            "type": "event",
            "event": event_type,
            "data": data,
            "timestamp": datetime.utcnow().isoformat(),
        })

    async def send_chat_message(self, stream_id: str, user: str, message: str):
        await self.broadcast(stream_id, {
            "type": "chat",
            "user": user,
            "message": message,
            "timestamp": datetime.utcnow().isoformat(),
        })

    def get_viewer_count(self, stream_id: str) -> int:
        return self.viewer_counts.get(stream_id, 0)


manager = ConnectionManager()


async def handle_live_ws(
    websocket: WebSocket,
    stream_id: str,
    user_id: str | None = None,
):
    await manager.connect(websocket, stream_id, user_id)
    try:
        await manager.broadcast(stream_id, {
            "type": "connected",
            "stream_id": stream_id,
            "user_id": user_id,
        })

        while True:
            try:
                data = await asyncio.wait_for(websocket.receive_text(), timeout=30)
                message = json.loads(data)
                msg_type = message.get("type")

                if msg_type == "ping":
                    await websocket.send_text(json.dumps({"type": "pong"}))
                elif msg_type == "chat":
                    await manager.send_chat_message(
                        stream_id,
                        message.get("user", "anonymous"),
                        message.get("message", ""),
                    )
                elif msg_type == "like":
                    await manager.broadcast(stream_id, {
                        "type": "like",
                        "user_id": user_id,
                        "timestamp": datetime.utcnow().isoformat(),
                    })

            except asyncio.TimeoutError:
                try:
                    await websocket.send_text(json.dumps({"type": "ping"}))
                except Exception:
                    break
            except json.JSONDecodeError:
                continue

    except WebSocketDisconnect:
        pass
    except Exception as e:
        logger.error(f"WebSocket error for stream {stream_id}: {e}")
    finally:
        await manager.disconnect(websocket, stream_id, user_id)
