import asyncio
import json
import logging
import time
from typing import (Any, Callable, Dict, List, Optional, Set)
from collections import defaultdict
from dataclasses import dataclass, field
from enum import Enum

from fastapi import WebSocket, WebSocketDisconnect

from app.config import settings

logger = logging.getLogger("7963.websocket_manager")


class MessageType(Enum):
    TELEMETRY = "telemetry"
    LIVESTREAM = "livestream"
    NOTIFICATION = "notification"
    TRENDING = "trending"
    CHAT = "chat"
    ALERT = "alert"
    SYSTEM = "system"
    DATA_UPDATE = "data_update"


@dataclass
class WSClient:
    websocket: WebSocket
    client_id: str
    user_id: Optional[str] = None
    channels: Set[str] = field(default_factory=set)
    connected_at: float = field(default_factory=time.time)
    last_activity: float = field(default_factory=time.time)
    metadata: Dict[str, Any] = field(default_factory=dict)
    message_count: int = 0


class WebSocketManager:
    def __init__(self):
        self._clients: Dict[str, WSClient] = {}
        self._channels: Dict[str, Set[str]] = defaultdict(set)
        self._user_clients: Dict[str, Set[str]] = defaultdict(set)
        self._stats = {
            "total_connections": 0,
            "active_connections": 0,
            "messages_sent": 0,
            "messages_received": 0,
        }

    async def connect(self, websocket: WebSocket,
                       client_id: str,
                       user_id: Optional[str] = None,
                       channels: Optional[List[str]] = None) -> WSClient:
        await websocket.accept()
        client = WSClient(
            websocket=websocket,
            client_id=client_id,
            user_id=user_id,
            channels=set(channels or []),
        )
        self._clients[client_id] = client
        self._stats["total_connections"] += 1
        self._stats["active_connections"] = len(self._clients)

        for channel in client.channels:
            self._channels[channel].add(client_id)

        if user_id:
            self._user_clients[user_id].add(client_id)

        logger.debug(f"WS connected: {client_id}")
        return client

    async def disconnect(self, client_id: str):
        client = self._clients.pop(client_id, None)
        if client:
            for channel in client.channels:
                self._channels[channel].discard(client_id)
                if not self._channels[channel]:
                    del self._channels[channel]

            if client.user_id:
                self._user_clients[client.user_id].discard(client_id)
                if not self._user_clients[client.user_id]:
                    del self._user_clients[client.user_id]

            self._stats["active_connections"] = len(self._clients)
            logger.debug(f"WS disconnected: {client_id}")

    async def send_personal(self, client_id: str, message_type: str,
                             data: Any):
        client = self._clients.get(client_id)
        if client:
            try:
                payload = {
                    "type": message_type,
                    "data": data,
                    "timestamp": time.time(),
                }
                await client.websocket.send_json(payload)
                client.last_activity = time.time()
                client.message_count += 1
                self._stats["messages_sent"] += 1
            except Exception:
                await self.disconnect(client_id)

    async def broadcast(self, message_type: str, data: Any,
                         channel: Optional[str] = None):
        if channel:
            client_ids = self._channels.get(channel, set()).copy()
        else:
            client_ids = set(self._clients.keys())

        payload = {
            "type": message_type,
            "data": data,
            "timestamp": time.time(),
            "channel": channel,
        }

        disconnected = []
        for client_id in client_ids:
            client = self._clients.get(client_id)
            if client:
                try:
                    await client.websocket.send_json(payload)
                    client.last_activity = time.time()
                    client.message_count += 1
                    self._stats["messages_sent"] += 1
                except Exception:
                    disconnected.append(client_id)

        for cid in disconnected:
            await self.disconnect(cid)

    async def broadcast_to_users(self, user_ids: List[str],
                                   message_type: str, data: Any):
        client_ids = set()
        for uid in user_ids:
            client_ids.update(self._user_clients.get(uid, set()))

        payload = {
            "type": message_type,
            "data": data,
            "timestamp": time.time(),
        }

        disconnected = []
        for client_id in client_ids:
            client = self._clients.get(client_id)
            if client:
                try:
                    await client.websocket.send_json(payload)
                    self._stats["messages_sent"] += 1
                except Exception:
                    disconnected.append(client_id)

        for cid in disconnected:
            await self.disconnect(cid)

    async def send_telemetry(self, client_id: str, telemetry_data: Dict):
        await self.send_personal(client_id, MessageType.TELEMETRY.value,
                                 telemetry_data)

    async def broadcast_livestream(self, stream_id: str, data: Any):
        await self.broadcast(
            MessageType.LIVESTREAM.value, data,
            channel=f"livestream:{stream_id}"
        )

    async def send_notification(self, user_id: str, notification: Dict):
        client_ids = self._user_clients.get(user_id, set()).copy()
        for cid in client_ids:
            await self.send_personal(cid, MessageType.NOTIFICATION.value,
                                     notification)

    async def handle_client(self, websocket: WebSocket, client_id: str,
                             user_id: Optional[str] = None):
        client = await self.connect(websocket, client_id, user_id)
        try:
            while True:
                data = await websocket.receive_json()
                client.last_activity = time.time()
                self._stats["messages_received"] += 1

                msg_type = data.get("type", "")
                msg_data = data.get("data", {})
                channel = data.get("channel")

                if msg_type == "subscribe":
                    if channel:
                        client.channels.add(channel)
                        self._channels[channel].add(client_id)
                        await self.send_personal(
                            client_id, "subscribed",
                            {"channel": channel}
                        )
                elif msg_type == "unsubscribe":
                    if channel:
                        client.channels.discard(channel)
                        self._channels[channel].discard(client_id)
                elif msg_type == "ping":
                    await self.send_personal(client_id, "pong", {})

        except WebSocketDisconnect:
            pass
        except Exception as e:
            logger.error(f"WS handler error [{client_id}]: {e}")
        finally:
            await self.disconnect(client_id)

    async def get_active_clients(self) -> int:
        return len(self._clients)

    async def get_channel_clients(self, channel: str) -> int:
        return len(self._channels.get(channel, set()))

    async def get_stats(self) -> Dict:
        return {
            **self._stats,
            "active_connections": len(self._clients),
            "channels": len(self._channels),
        }


ws_manager = WebSocketManager()
