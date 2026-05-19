from typing import Optional
from fastapi import APIRouter, HTTPException, Query, Path, WebSocket, WebSocketDisconnect
from sqlalchemy import select, func

from app.core.database import db
from app.core.redis_manager import redis_manager
from app.core.websocket_manager import ws_manager
from app.core.elasticsearch_manager import es_manager
from app.models.livestream import LiveStream
from app.utils.pagination import PageParams, paginate
from app.utils.serializers import serialize_rows
from app.utils.compression import json_response

router = APIRouter(prefix="/api/v1/livestreams", tags=["livestreams"])


@router.get("")
async def list_livestreams(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    status: Optional[str] = "live",
    category: Optional[str] = None,
):
    cache_key = f"livestreams:list:{page}:{size}:{status}:{category}"
    cached = await redis_manager.get("api", cache_key)
    if cached:
        return json_response(cached)

    query = select(LiveStream)
    if status:
        query = query.where(LiveStream.status == status)
    if category:
        query = query.where(LiveStream.category == category)
    query = query.order_by(LiveStream.viewer_count.desc())

    result = await db.paginate(query, page=page, page_size=size)
    items = serialize_rows(result["items"])
    response_data = paginate(items, result["total"], PageParams(page=page, size=size)).to_dict()
    await redis_manager.set("api", cache_key, response_data, ttl=30)
    return json_response(response_data)


@router.get("/{stream_id}")
async def get_livestream(stream_id: str = Path(...)):
    row = await db.fetch_one(
        LiveStream.__table__.select().where(LiveStream.id == stream_id)
    )
    if not row:
        raise HTTPException(status_code=404, detail="Livestream not found")
    return json_response(serialize_rows([row])[0])


@router.websocket("/ws/{stream_id}")
async def livestream_websocket(websocket: WebSocket, stream_id: str):
    await ws_manager.handle_client(
        websocket, f"stream:{stream_id}",
        channels=[f"livestream:{stream_id}"]
    )
