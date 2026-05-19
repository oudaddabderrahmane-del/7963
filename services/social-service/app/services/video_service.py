from fastapi import UploadFile, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from common_pkg.app.utils.helpers import generate_uuid
from app.models.video import VideoPost, VideoLike, VideoComment


async def upload_video(
    db: AsyncSession,
    user_id: str,
    title: str,
    description: str,
    video_type: str,
    file: UploadFile,
) -> VideoPost:
    allowed_types = {"video/mp4", "video/webm", "video/quicktime", "video/x-msvideo"}
    if file.content_type not in allowed_types:
        raise HTTPException(status_code=400, detail=f"Invalid video type: {file.content_type}")

    import httpx
    from app.config import settings
    file_bytes = await file.read()

    async with httpx.AsyncClient(base_url=settings.MEDIA_SERVICE_URL, timeout=300) as client:
        files = {"file": (file.filename, file_bytes, file.content_type)}
        resp = await client.post(
            "/api/v1/media/upload",
            data={"content_type": "video", "metadata": '{"source": "social-service"}'},
            files=files,
        )
        if resp.status_code != 200:
            raise HTTPException(status_code=500, detail="Media upload failed")
        media_data = resp.json()["data"]

    video = VideoPost(
        user_id=user_id,
        title=title,
        description=description,
        video_url=media_data.get("url", ""),
        thumbnail_url=media_data.get("thumbnail_url"),
        duration=media_data.get("duration"),
        video_type=video_type,
    )
    db.add(video)
    await db.flush()
    await db.refresh(video)

    try:
        async with httpx.AsyncClient(base_url=settings.FEED_SERVICE_URL, timeout=5) as client:
            await client.post("/api/v1/feed/engage", json={
                "content_id": str(video.id),
                "content_type": video_type,
                "engagement_type": "upload",
                "weight": 10.0,
                "user_id": user_id,
            })
    except Exception:
        pass

    return video


async def like_video(db: AsyncSession, video_id: str, user_id: str) -> dict:
    result = await db.execute(
        select(VideoLike).where(VideoLike.video_id == video_id, VideoLike.user_id == user_id)
    )
    existing = result.scalar_one_or_none()
    if existing:
        await db.delete(existing)
        await db.flush()
        await db.execute(VideoPost.__table__.update().where(VideoPost.id == video_id).values(likes=VideoPost.likes - 1))
        await db.flush()
        return {"liked": False}
    like = VideoLike(video_id=video_id, user_id=user_id)
    db.add(like)
    await db.flush()
    await db.execute(VideoPost.__table__.update().where(VideoPost.id == video_id).values(likes=VideoPost.likes + 1))
    await db.flush()
    return {"liked": True}


async def comment_on_video(
    db: AsyncSession, video_id: str, user_id: str, text: str
) -> VideoComment:
    comment = VideoComment(video_id=video_id, user_id=user_id, text=text)
    db.add(comment)
    await db.flush()
    await db.refresh(comment)
    result = await db.execute(
        select(VideoPost).where(VideoPost.id == video_id)
    )
    video = result.scalar_one_or_none()
    if video:
        video.comments_count += 1
        await db.flush()
    return comment
