from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.models import Video, VideoLike
from app.schemas import VideoCreate, VideoUpdate
from fastapi import HTTPException, status
import logging

logger = logging.getLogger(__name__)


class VideoService:

    @staticmethod
    async def create_video(db: AsyncSession, user_id: int, video_create: VideoCreate):
        db_video = Video(
            user_id=user_id,
            title=video_create.title,
            description=video_create.description,
            video_url=video_create.video_url,
            thumbnail_url=video_create.thumbnail_url,
            duration=video_create.duration,
            video_type=video_create.video_type or "upload",
            category=video_create.category,
            is_published=True,
        )
        db.add(db_video)
        await db.commit()
        await db.refresh(db_video)
        logger.info(f"Created video {db_video.id} by user {user_id}")
        return db_video

    @staticmethod
    async def get_video(db: AsyncSession, video_id: int):
        result = await db.execute(select(Video).where(Video.id == video_id, Video.is_published == True))
        video = result.scalar_one_or_none()
        if not video:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Video not found")
        return video

    @staticmethod
    async def list_videos(db: AsyncSession, category: str = None, skip: int = 0, limit: int = 20):
        q = select(Video).where(Video.is_published == True)
        if category:
            q = q.where(Video.category == category)
        q = q.offset(skip).limit(limit).order_by(Video.created_at.desc())
        result = await db.execute(q)
        return result.scalars().all()

    @staticmethod
    async def get_user_videos(db: AsyncSession, user_id: int, skip: int = 0, limit: int = 20):
        result = await db.execute(
            select(Video).where(Video.user_id == user_id, Video.is_published == True)
            .offset(skip).limit(limit).order_by(Video.created_at.desc())
        )
        return result.scalars().all()

    @staticmethod
    async def update_video(db: AsyncSession, video_id: int, user_id: int, video_update: VideoUpdate):
        video = await VideoService.get_video(db, video_id)
        if video.user_id != user_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized")
        update_data = video_update.dict(exclude_unset=True)
        for key, value in update_data.items():
            setattr(video, key, value)
        db.add(video)
        await db.commit()
        await db.refresh(video)
        return video

    @staticmethod
    async def delete_video(db: AsyncSession, video_id: int, user_id: int):
        video = await VideoService.get_video(db, video_id)
        if video.user_id != user_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized")
        video.is_published = False
        db.add(video)
        await db.commit()
        logger.info(f"Deleted video {video_id}")

    @staticmethod
    async def like_video(db: AsyncSession, video_id: int, user_id: int):
        result = await db.execute(select(VideoLike).where(VideoLike.video_id == video_id, VideoLike.user_id == user_id))
        if result.scalar_one_or_none():
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Already liked")
        like = VideoLike(video_id=video_id, user_id=user_id)
        db.add(like)
        await db.commit()

    @staticmethod
    async def unlike_video(db: AsyncSession, video_id: int, user_id: int):
        result = await db.execute(select(VideoLike).where(VideoLike.video_id == video_id, VideoLike.user_id == user_id))
        like = result.scalar_one_or_none()
        if not like:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Like not found")
        await db.delete(like)
        await db.commit()

    @staticmethod
    async def record_view(db: AsyncSession, video_id: int):
        result = await db.execute(select(Video).where(Video.id == video_id))
        video = result.scalar_one_or_none()
        if video:
            video.views = (video.views or 0) + 1
            db.add(video)
            await db.commit()
