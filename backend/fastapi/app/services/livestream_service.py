from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.models import Livestream
from fastapi import HTTPException, status
import logging

logger = logging.getLogger(__name__)


class LivestreamService:

    @staticmethod
    async def create(db: AsyncSession, user_id: int, title: str, category: str, description: str = None):
        stream = Livestream(
            author_id=user_id,
            title=title,
            category=category,
            description=description or "",
            is_live=False,
            viewers=0,
        )
        db.add(stream)
        await db.commit()
        await db.refresh(stream)
        return stream

    @staticmethod
    async def get(db: AsyncSession, stream_id: int):
        result = await db.execute(select(Livestream).where(Livestream.id == stream_id))
        stream = result.scalar_one_or_none()
        if not stream:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Livestream not found")
        return stream

    @staticmethod
    async def list(db: AsyncSession, category: str = None, is_live: bool = None, skip: int = 0, limit: int = 20):
        q = select(Livestream)
        if category:
            q = q.where(Livestream.category == category)
        if is_live is not None:
            q = q.where(Livestream.is_live == is_live)
        q = q.offset(skip).limit(limit).order_by(Livestream.started_at.desc().nullslast(), Livestream.created_at.desc())
        result = await db.execute(q)
        return result.scalars().all()

    @staticmethod
    async def get_user_streams(db: AsyncSession, user_id: int, skip: int = 0, limit: int = 20):
        result = await db.execute(
            select(Livestream).where(Livestream.author_id == user_id)
            .offset(skip).limit(limit).order_by(Livestream.created_at.desc())
        )
        return result.scalars().all()

    @staticmethod
    async def update(db: AsyncSession, stream_id: int, user_id: int, **kwargs):
        stream = await LivestreamService.get(db, stream_id)
        if stream.author_id != user_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized")
        for key, val in kwargs.items():
            if val is not None:
                setattr(stream, key, val)
        db.add(stream)
        await db.commit()
        await db.refresh(stream)
        return stream

    @staticmethod
    async def delete(db: AsyncSession, stream_id: int, user_id: int):
        stream = await LivestreamService.get(db, stream_id)
        if stream.author_id != user_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized")
        await db.delete(stream)
        await db.commit()
        logger.info(f"Deleted livestream {stream_id}")

    @staticmethod
    async def go_live(db: AsyncSession, stream_id: int, user_id: int):
        stream = await LivestreamService.get(db, stream_id)
        if stream.author_id != user_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized")
        stream.is_live = True
        stream.started_at = func.now()
        db.add(stream)
        await db.commit()
        await db.refresh(stream)
        return stream

    @staticmethod
    async def end_live(db: AsyncSession, stream_id: int, user_id: int):
        stream = await LivestreamService.get(db, stream_id)
        if stream.author_id != user_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized")
        stream.is_live = False
        db.add(stream)
        await db.commit()
        await db.refresh(stream)
        return stream
