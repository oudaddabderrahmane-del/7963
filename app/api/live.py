from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, desc

from app.core.database import db
from app.models.user import User
from app.models.livestream import LiveStream
from app.middleware.auth import require_auth

router = APIRouter(prefix="/api/v1/live", tags=["live"])


@router.post("/streams")
async def create_stream(data: dict, user: User = Depends(require_auth)):
    stream = LiveStream(
        user_id=user.id,
        title=data.get("title", "Live Stream"),
        description=data.get("description"),
        category=data.get("category", "general"),
        is_live=False,
    )
    async with db.get_session() as session:
        session.add(stream)
        await session.commit()
        await session.refresh(stream)

    return {"success": True, "data": {"id": str(stream.id), "title": stream.title}}


@router.get("/streams/live")
async def get_live_streams(category: Optional[str] = Query(None)):
    query = select(LiveStream).where(LiveStream.is_live == True)
    if category:
        query = query.where(LiveStream.category == category)
    query = query.order_by(desc(LiveStream.viewer_count))
    rows = await db.fetch_all(query)

    return {
        "success": True,
        "data": [
            {
                "id": str(r.id),
                "user_id": str(r.user_id),
                "title": r.title,
                "category": r.category,
                "viewer_count": r.viewer_count,
                "started_at": r.started_at.isoformat() if r.started_at else None,
            }
            for r in rows
        ],
    }


@router.get("/streams/{stream_id}/analytics")
async def stream_analytics(stream_id: str):
    stream = await db.fetch_one(select(LiveStream).where(LiveStream.id == stream_id))
    if not stream:
        raise HTTPException(status_code=404, detail="Stream not found")

    return {
        "success": True,
        "data": {
            "title": stream.title,
            "viewer_count": stream.viewer_count,
            "peak_viewers": stream.peak_viewers,
            "duration_minutes": stream.duration_minutes,
            "is_live": stream.is_live,
        },
    }
