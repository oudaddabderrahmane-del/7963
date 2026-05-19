from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.core.database import get_db
from app.core.security import get_current_admin
from app.models import Post, Video, Livestream, User, Comment
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/dashboard")
async def admin_dashboard(
    admin: dict = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    users = (await db.execute(select(func.count(User.id)))).scalar() or 0
    posts = (await db.execute(select(func.count(Post.id)).where(Post.is_published == True))).scalar() or 0
    videos = (await db.execute(select(func.count(Video.id)).where(Video.is_published == True))).scalar() or 0
    streams = (await db.execute(select(func.count(Livestream.id)).where(Livestream.is_live == True))).scalar() or 0
    comments = (await db.execute(select(func.count(Comment.id)))).scalar() or 0
    return {
        "success": True,
        "data": {
            "users": users,
            "posts": posts,
            "videos": videos,
            "live_streams": streams,
            "comments": comments,
        },
    }


@router.get("/users")
async def admin_list_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    admin: dict = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(User).offset(skip).limit(limit).order_by(User.created_at.desc()))
    users = result.scalars().all()
    total = (await db.execute(select(func.count(User.id)))).scalar() or 0
    return {"success": True, "data": [u.to_dict() for u in users], "total": total}


@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def admin_delete_user(
    user_id: int,
    admin: dict = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    user.is_active = False
    db.add(user)
    await db.commit()
    logger.info(f"Admin {admin['user_id']} deactivated user {user_id}")
    return None


@router.get("/content")
async def admin_list_content(
    content_type: str = Query("all", regex="^(all|posts|videos|streams)$"),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    admin: dict = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    result = {"posts": [], "videos": [], "streams": []}
    if content_type in ("all", "posts"):
        posts = (await db.execute(select(Post).where(Post.is_published == True).offset(skip).limit(limit).order_by(Post.created_at.desc()))).scalars().all()
        result["posts"] = [{"id": p.id, "title": p.title, "author_id": p.author_id, "created_at": str(p.created_at), "type": "post"} for p in posts]
    if content_type in ("all", "videos"):
        vids = (await db.execute(select(Video).where(Video.is_published == True).offset(skip).limit(limit).order_by(Video.created_at.desc()))).scalars().all()
        result["videos"] = [{"id": v.id, "title": v.title, "user_id": v.user_id, "created_at": str(v.created_at), "type": "video"} for v in vids]
    if content_type in ("all", "streams"):
        streams = (await db.execute(select(Livestream).offset(skip).limit(limit).order_by(Livestream.created_at.desc()))).scalars().all()
        result["streams"] = [{"id": s.id, "title": s.title, "author_id": s.author_id, "created_at": str(s.created_at), "type": "stream"} for s in streams]
    return {"success": True, "data": result}


@router.delete("/content/{content_type}/{content_id}", status_code=status.HTTP_204_NO_CONTENT)
async def admin_delete_content(
    content_type: str,
    content_id: int,
    admin: dict = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    if content_type == "post":
        result = await db.execute(select(Post).where(Post.id == content_id))
        item = result.scalar_one_or_none()
        if item:
            item.is_published = False
    elif content_type == "video":
        result = await db.execute(select(Video).where(Video.id == content_id))
        item = result.scalar_one_or_none()
        if item:
            item.is_published = False
    elif content_type == "stream":
        result = await db.execute(select(Livestream).where(Livestream.id == content_id))
        item = result.scalar_one_or_none()
        if item:
            await db.delete(item)
    else:
        raise HTTPException(status_code=400, detail="Invalid content type")
    if not item:
        raise HTTPException(status_code=404, detail="Content not found")
    db.add(item)
    await db.commit()
    logger.info(f"Admin {admin['user_id']} deleted {content_type} {content_id}")
    return None


@router.get("/reports")
async def admin_reports(admin: dict = Depends(get_current_admin), db: AsyncSession = Depends(get_db)):
    posts_by_day = (await db.execute(
        select(func.date_trunc('day', Post.created_at), func.count(Post.id))
        .where(Post.is_published == True)
        .group_by(func.date_trunc('day', Post.created_at))
        .order_by(func.date_trunc('day', Post.created_at).desc())
        .limit(30)
    )).all()
    return {
        "success": True,
        "data": {
            "posts_by_day": [{"date": str(r[0]), "count": r[1]} for r in posts_by_day],
        },
    }
