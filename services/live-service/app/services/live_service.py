import secrets
from datetime import datetime, timezone

from app.models.live import Stream


class LiveService:
    def __init__(self):
        self._redis = None

    async def _get_redis(self):
        if self._redis is None:
            import redis.asyncio as aioredis
            from app.config import settings
            self._redis = aioredis.from_url(settings.REDIS_URL, decode_responses=True)
        return self._redis

    async def _invalidate_stream_cache(self, stream_id: str):
        try:
            r = await self._get_redis()
            await r.delete(f"stream:{stream_id}")
        except Exception:
            pass

    async def create_stream(self, db, user_id: str, data: dict) -> Stream:
        stream_key = secrets.token_hex(16)
        ingest_url = f"rtmp://live.7963.app/ingest/{stream_key}"
        stream = Stream(
            user_id=user_id,
            title=data.get("title", "Untitled Stream"),
            description=data.get("description"),
            category=data.get("category"),
            tags=data.get("tags"),
            status="upcoming" if data.get("is_scheduled") else "live",
            stream_key=stream_key,
            ingest_url=ingest_url,
            scheduled_start=data.get("scheduled_start"),
            started_at=None if data.get("is_scheduled") else datetime.now(timezone.utc),
        )
        db.add(stream)
        await db.flush()
        stream.playback_url = f"https://live.7963.app/play/{stream.id}"
        await self._invalidate_stream_cache(stream.id)
        return stream

    async def get_stream(self, db, stream_id: str) -> Stream | None:
        from sqlalchemy import select
        result = await db.execute(select(Stream).where(Stream.id == stream_id))
        return result.scalar_one_or_none()

    async def update_stream(self, db, stream_id: str, user_id: str, data: dict) -> Stream | None:
        stream = await self.get_stream(db, stream_id)
        if not stream or stream.user_id != user_id:
            return None
        for key, value in data.items():
            if hasattr(stream, key) and value is not None:
                setattr(stream, key, value)
        await self._invalidate_stream_cache(stream_id)
        return stream

    async def end_stream(self, db, stream_id: str, user_id: str) -> Stream | None:
        stream = await self.get_stream(db, stream_id)
        if not stream or stream.user_id != user_id:
            return None
        stream.status = "ended"
        stream.ended_at = datetime.now(timezone.utc)
        if stream.started_at:
            stream.duration_seconds = int((stream.ended_at - stream.started_at).total_seconds())
        await self._invalidate_stream_cache(stream_id)
        return stream

    async def list_streams(self, db, status: str = "live", page: int = 1, page_size: int = 20) -> dict:
        from sqlalchemy import select, func, desc
        query = select(Stream)
        count_query = select(func.count()).select_from(Stream)
        if status and status != "all":
            query = query.where(Stream.status == status)
            count_query = count_query.where(Stream.status == status)
        total_result = await db.execute(count_query)
        total = total_result.scalar()
        query = query.order_by(desc(Stream.created_at)).offset((page - 1) * page_size).limit(page_size)
        result = await db.execute(query)
        streams = result.scalars().all()
        return {"data": [self._stream_to_dict(s) for s in streams], "total": total, "page": page, "page_size": page_size}

    async def get_stream_analytics(self, db, stream_id: str) -> dict:
        stream = await self.get_stream(db, stream_id)
        if not stream:
            return {}
        from sqlalchemy import select, func
        chat_count_result = await db.execute(
            select(func.count()).select_from(type("M", (object,), {"__tablename__": "stream_chat_messages"})())
        )
        from sqlalchemy import text as sa_text
        chat_count = (await db.execute(sa_text("SELECT COUNT(*) FROM stream_chat_messages WHERE stream_id = :sid"), {"sid": stream_id})).scalar()
        return {
            "viewer_count": stream.viewer_count,
            "peak_viewers": stream.peak_viewers,
            "total_views": stream.total_views,
            "total_likes": stream.total_likes,
            "total_chat_messages": chat_count or 0,
            "duration_seconds": stream.duration_seconds,
            "engagement_rate": round((stream.total_likes + (chat_count or 0)) / max(stream.viewer_count, 1) * 100, 2),
        }

    async def get_trending_streams(self, db, page: int = 1, page_size: int = 20) -> dict:
        from sqlalchemy import select, desc
        query = select(Stream).where(Stream.status == "live").order_by(desc(Stream.viewer_count + Stream.boost_score * 100))
        query = query.offset((page - 1) * page_size).limit(page_size)
        result = await db.execute(query)
        streams = result.scalars().all()
        return {"data": [self._stream_to_dict(s) for s in streams], "page": page, "page_size": page_size}

    async def get_featured_streams(self, db, page: int = 1, page_size: int = 20) -> dict:
        from sqlalchemy import select, desc
        query = select(Stream).where(Stream.is_featured == True, Stream.status == "live")
        query = query.order_by(desc(Stream.boost_score)).offset((page - 1) * page_size).limit(page_size)
        result = await db.execute(query)
        streams = result.scalars().all()
        return {"data": [self._stream_to_dict(s) for s in streams], "page": page, "page_size": page_size}

    def calculate_ranking_boost(self, stream: Stream) -> float:
        viewers = stream.viewer_count or 0
        engagement = (stream.total_likes or 0) + (stream.total_chat_messages or 0)
        boost = (viewers * 0.5 + engagement * 0.3 + (stream.boost_score or 0) * 0.2) / 100
        return round(boost, 4)

    def _stream_to_dict(self, s: Stream) -> dict:
        return {
            "id": s.id,
            "user_id": s.user_id,
            "title": s.title,
            "description": s.description,
            "category": s.category,
            "tags": s.tags,
            "status": s.status,
            "playback_url": s.playback_url,
            "thumbnail_url": s.thumbnail_url,
            "viewer_count": s.viewer_count,
            "peak_viewers": s.peak_viewers,
            "total_views": s.total_views,
            "total_likes": s.total_likes,
            "is_featured": s.is_featured,
            "boost_score": s.boost_score,
            "scheduled_start": s.scheduled_start.isoformat() if s.scheduled_start else None,
            "started_at": s.started_at.isoformat() if s.started_at else None,
            "ended_at": s.ended_at.isoformat() if s.ended_at else None,
            "created_at": s.created_at.isoformat() if s.created_at else None,
        }
