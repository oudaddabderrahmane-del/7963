import json
import uuid
from typing import Dict, Set

from fastapi import WebSocket


class PresenceWebSocketManager:
    def __init__(self):
        self.active_connections: Dict[uuid.UUID, Set[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, user_id: uuid.UUID):
        await websocket.accept()
        if user_id not in self.active_connections:
            self.active_connections[user_id] = set()
        self.active_connections[user_id].add(websocket)
        await self.broadcast_presence(user_id, "online")

    async def disconnect(self, user_id: uuid.UUID, websocket: WebSocket):
        if user_id in self.active_connections:
            self.active_connections[user_id].discard(websocket)
            if not self.active_connections[user_id]:
                del self.active_connections[user_id]
                await self.broadcast_presence(user_id, "offline")

    async def broadcast_presence(self, user_id: uuid.UUID, status: str):
        message = json.dumps({
            "type": "presence",
            "user_id": str(user_id),
            "status": status,
        })
        for uid, connections in self.active_connections.items():
            if uid != user_id:
                for conn in connections:
                    try:
                        await conn.send_text(message)
                    except Exception:
                        pass

    async def broadcast_typing(self, user_id: uuid.UUID, conversation_id: uuid.UUID):
        message = json.dumps({
            "type": "typing",
            "user_id": str(user_id),
            "conversation_id": str(conversation_id),
        })
        for connections in self.active_connections.values():
            for conn in connections:
                try:
                    await conn.send_text(message)
                except Exception:
                    pass

    async def broadcast_reaction(self, target_type: str, target_id: uuid.UUID, reaction: dict):
        message = json.dumps({
            "type": "reaction",
            "target_type": target_type,
            "target_id": str(target_id),
            "reaction": reaction,
        })
        for connections in self.active_connections.values():
            for conn in connections:
                try:
                    await conn.send_text(message)
                except Exception:
                    pass

    async def send_personal_message(self, user_id: uuid.UUID, message: dict):
        if user_id in self.active_connections:
            for conn in self.active_connections[user_id]:
                try:
                    await conn.send_json(message)
                except Exception:
                    pass


presence_manager = PresenceWebSocketManager()
