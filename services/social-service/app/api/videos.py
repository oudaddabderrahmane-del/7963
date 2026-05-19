from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc
from common_pkg.app.database.session import get_db
from common_pkg.app.security.rbac import get_current_user
from common_pkg.app.models.user import User
from common_pkg.app.utils.helpers import paginate
from app.services.video_service import upload_video, like_video, comment_on_video
from app.models.video import VideoPost, VideoLike, VideoComment

router = APIRouter(prefix="/api/v1/videos", tags=["videos"])


@router.post("/upload")
async def upload_video_endpoint(
    title: str = Form(...),
    description: str = Form(""),
    video_type: str = Form("short"),
    file: UploadFile = File(...),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    video = await upload_video(db, str(user.id), title, description, video_type, file)
    return {"success": True, "data": video}


@router.get("/feed")
async def video_feed(
    page: int = 1,
    page_size: int = 20,
    video_type: str | None = None,
    db: AsyncSession = Depends(get_db),
):
    query = select(VideoPost).where(VideoPost.is_active == True)
    if video_type:
        query = query.where(VideoPost.video_type == video_type)
    query = query.order_by(desc(VideoPost.created_at))
    items, total, page, pages = await paginate(query, page, page_size, db)
    return {"success": True, "data": items, "total": total, "page": page, "pages": pages}


@router.get("/trending")
async def trending_videos(
    page: int = 1,
    page_size: int = 10,
    db: AsyncSession = Depends(get_db),
):
    query = (
        select(VideoPost)
        .where(VideoPost.is_active == True)
        .order_by(desc(VideoPost.views + VideoPost.likes * 10 + VideoPost.comments_count * 20))
    )
    items, total, page, pages = await paginate(query, page, page_size, db)
    return {"success": True, "data": items, "total": total, "page": page, "pages": pages}


@router.get("/{video_id}")
async def get_video(video_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(VideoPost).where(VideoPost.id == video_id, VideoPost.is_active == True)
    )
    video = result.scalar_one_or_none()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    video.views += 1
    await db.flush()
    return {"success": True, "data": video}


@router.post("/{video_id}/like")
async def like_video_endpoint(
    video_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await like_video(db, video_id, str(user.id))
    return {"success": True, "data": result}


@router.post("/{video_id}/comment")
async def comment_on_video_endpoint(
    video_id: str,
    data: dict,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    text = data.get("text", "")
    if not text:
        raise HTTPException(status_code=400, detail="Comment text required")
    comment = await comment_on_video(db, video_id, str(user.id), text)
    return {"success": True, "data": comment}


@router.get("/{video_id}/comments")
async def get_video_comments(
    video_id: str,
    page: int = 1,
    page_size: int = 20,
    db: AsyncSession = Depends(get_db),
):
    query = (
        select(VideoComment)
        .where(VideoComment.video_id == video_id, VideoComment.is_active == True)
        .order_by(desc(VideoComment.created_at))
    )
    items, total, page, pages = await paginate(query, page, page_size, db)
    return {"success": True, "data": items, "total": total, "page": page, "pages": pages}
