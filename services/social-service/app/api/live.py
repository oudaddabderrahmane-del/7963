import uuid
from datetime import datetime
from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from common_pkg.app.database.session import get_db
from common_pkg.app.security.rbac import get_current_user, optional_current_user
from common_pkg.app.models.user import User
from common_pkg.app.utils.helpers import paginate
from app.services.live_service import start_stream, end_stream
from app.models.live import LiveStream

router = APIRouter(prefix="/api/v1/live", tags=["live"])


@router.post("/start")
async def start_live_stream(
    data: dict,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    stream = await start_stream(db, str(user.id), data)
    return {"success": True, "data": stream}


@router.post("/end")
async def end_live_stream(
    data: dict,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    stream_id = data.get("stream_id", "")
    if not stream_id:
        raise HTTPException(status_code=400, detail="stream_id required")
    stream = await end_stream(db, stream_id, str(user.id))
    return {"success": True, "data": stream}


@router.get("/active")
async def active_streams(
    page: int = 1,
    page_size: int = 20,
    db: AsyncSession = Depends(get_db),
):
    query = (
        select(LiveStream)
        .where(LiveStream.status == "live", LiveStream.is_active == True)
        .order_by(desc(LiveStream.viewer_count))
    )
    items, total, page, pages = await paginate(query, page, page_size, db)
    return {"success": True, "data": items, "total": total, "page": page, "pages": pages}


@router.get("/{stream_id}")
async def get_stream(stream_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(LiveStream).where(LiveStream.id == stream_id, LiveStream.is_active == True)
    )
    stream = result.scalar_one_or_none()
    if not stream:
        raise HTTPException(status_code=404, detail="Stream not found")
    return {"success": True, "data": stream}


connected_clients: dict[str, list[WebSocket]] = {}


@router.websocket("/ws/{stream_id}")
async def live_chat_websocket(websocket: WebSocket, stream_id: str):
    await websocket.accept()
    if stream_id not in connected_clients:
        connected_clients[stream_id] = []
    connected_clients[stream_id].append(websocket)
    try:
        while True:
            data = await websocket.receive_json()
            msg_type = data.get("type", "chat")
            if msg_type == "chat":
                for client in connected_clients.get(stream_id, []):
                    if client != websocket:
                        try:
                            await client.send_json({
                                "type": "chat",
                                "user_id": data.get("user_id"),
                                "text": data.get("text", ""),
                                "timestamp": datetime.utcnow().isoformat(),
                            })
                        except Exception:
                            pass
            elif msg_type == "viewer_count":
                viewer_count = len(connected_clients.get(stream_id, []))
                for client in connected_clients.get(stream_id, []):
                    try:
                        await client.send_json({
                            "type": "viewer_count",
                            "count": viewer_count,
                        })
                    except Exception:
                        pass
    except WebSocketDisconnect:
        pass
    finally:
        if stream_id in connected_clients:
            connected_clients[stream_id] = [
                c for c in connected_clients[stream_id] if c != websocket
            ]
            if not connected_clients[stream_id]:
                del connected_clients[stream_id]
