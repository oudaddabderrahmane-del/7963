from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.security import get_current_user, get_current_admin
from app.services.livestream_service import LivestreamService
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/livestreams", tags=["livestreams"])


@router.get("/")
async def list_livestreams(
    category: str = Query(None),
    is_live: bool = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    streams = await LivestreamService.list(db, category, is_live, skip, limit)
    return {"success": True, "data": streams}


@router.get("/{stream_id}")
async def get_livestream(stream_id: int, db: AsyncSession = Depends(get_db)):
    stream = await LivestreamService.get(db, stream_id)
    return {"success": True, "data": stream}


@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_livestream(
    title: str = Query(...),
    category: str = Query(...),
    description: str = Query(None),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    user_id = int(current_user["user_id"])
    stream = await LivestreamService.create(db, user_id, title, category, description)
    return {"success": True, "data": stream}


@router.put("/{stream_id}")
async def update_livestream(
    stream_id: int,
    title: str = Query(None),
    category: str = Query(None),
    description: str = Query(None),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    user_id = int(current_user["user_id"])
    stream = await LivestreamService.update(db, stream_id, user_id, title=title, category=category, description=description)
    return {"success": True, "data": stream}


@router.delete("/{stream_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_livestream(
    stream_id: int,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    user_id = int(current_user["user_id"])
    await LivestreamService.delete(db, stream_id, user_id)
    return None


@router.post("/{stream_id}/go-live")
async def go_live(
    stream_id: int,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    user_id = int(current_user["user_id"])
    stream = await LivestreamService.go_live(db, stream_id, user_id)
    return {"success": True, "data": stream}


@router.post("/{stream_id}/end-live")
async def end_live(
    stream_id: int,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    user_id = int(current_user["user_id"])
    stream = await LivestreamService.end_live(db, stream_id, user_id)
    return {"success": True, "data": stream}


@router.get("/user/{user_id}")
async def get_user_livestreams(
    user_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    streams = await LivestreamService.get_user_streams(db, user_id, skip, limit)
    return {"success": True, "data": streams}
