from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from common_pkg.database.session import get_db
from common_pkg.security.rbac import get_current_user, optional_current_user
from app.services.feed_service import (
    get_feed,
    get_trending,
    get_latest,
    get_following,
    get_viral,
    get_content_score,
    record_engagement,
)

router = APIRouter(prefix="/api/v1/feed", tags=["feed"])


@router.get("/")
async def feed(
    feed_type: str = Query("trending", regex="^(trending|latest|following|viral)$"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: dict | None = Depends(optional_current_user),
):
    user_id = current_user.get("sub") if current_user else None
    return await get_feed(db, user_id, feed_type, page, page_size)


@router.get("/trending")
async def trending(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    return await get_trending(db, page, page_size)


@router.get("/latest")
async def latest(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    return await get_latest(db, page, page_size)


@router.get("/following")
async def following(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    user_id = current_user.get("sub")
    return await get_following(db, user_id, page, page_size)


@router.get("/viral")
async def viral(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    return await get_viral(db, page, page_size)


@router.get("/{content_id}/score")
async def content_score(
    content_id: str,
    db: AsyncSession = Depends(get_db),
):
    return await get_content_score(db, content_id)


@router.post("/engage")
async def engage(
    body: dict,
    db: AsyncSession = Depends(get_db),
    current_user: dict | None = Depends(optional_current_user),
):
    user_id = current_user.get("sub") if current_user else None
    await record_engagement(
        db,
        content_id=body["content_id"],
        content_type=body["content_type"],
        engagement_type=body["engagement_type"],
        weight=body.get("weight", 1.0),
        user_id=user_id,
    )
    return {"status": "recorded"}
