import uuid
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from common_pkg.app.utils.helpers import generate_uuid
from app.models.live import LiveStream


async def start_stream(db: AsyncSession, user_id: str, data: dict) -> LiveStream:
    stream_key = generate_uuid().replace("-", "")
    stream = LiveStream(
        user_id=user_id,
        title=data.get("title", "Untitled Stream"),
        description=data.get("description", ""),
        stream_key=stream_key,
        status="live",
        start_time=datetime.utcnow(),
    )
    db.add(stream)
    await db.flush()
    await db.refresh(stream)
    return stream


async def end_stream(db: AsyncSession, stream_id: str, user_id: str) -> LiveStream | None:
    result = await db.execute(
        select(LiveStream).where(LiveStream.id == stream_id, LiveStream.user_id == user_id)
    )
    stream = result.scalar_one_or_none()
    if not stream:
        return None
    stream.status = "ended"
    stream.end_time = datetime.utcnow()
    await db.flush()
    await db.refresh(stream)
    return stream
