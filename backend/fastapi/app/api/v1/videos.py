from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.security import get_current_user, get_current_admin
from app.schemas import VideoCreate, VideoUpdate, VideoResponse
from app.services import VideoService
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/videos", tags=["videos"])


@router.post("/", response_model=VideoResponse, status_code=status.HTTP_201_CREATED)
async def create_video(
    video_create: VideoCreate,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    user_id = int(current_user["user_id"])
    video = await VideoService.create_video(db, user_id, video_create)
    return video


@router.get("/", response_model=list)
async def list_videos(
    category: str = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    videos = await VideoService.list_videos(db, category, skip, limit)
    return videos


@router.get("/{video_id}", response_model=VideoResponse)
async def get_video(video_id: int, db: AsyncSession = Depends(get_db)):
    video = await VideoService.get_video(db, video_id)
    return video


@router.get("/user/{user_id}", response_model=list)
async def get_user_videos(
    user_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    videos = await VideoService.get_user_videos(db, user_id, skip, limit)
    return videos


@router.put("/{video_id}", response_model=VideoResponse)
async def update_video(
    video_id: int,
    video_update: VideoUpdate,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    user_id = int(current_user["user_id"])
    video = await VideoService.update_video(db, video_id, user_id, video_update)
    return video


@router.delete("/{video_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_video(
    video_id: int,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    user_id = int(current_user["user_id"])
    await VideoService.delete_video(db, video_id, user_id)
    return None


@router.post("/{video_id}/like", status_code=status.HTTP_200_OK)
async def like_video(
    video_id: int,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    user_id = int(current_user["user_id"])
    await VideoService.like_video(db, video_id, user_id)
    return {"message": "Video liked"}


@router.post("/{video_id}/unlike", status_code=status.HTTP_200_OK)
async def unlike_video(
    video_id: int,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    user_id = int(current_user["user_id"])
    await VideoService.unlike_video(db, video_id, user_id)
    return {"message": "Video unliked"}


@router.post("/{video_id}/view", status_code=status.HTTP_200_OK)
async def record_view(video_id: int, db: AsyncSession = Depends(get_db)):
    await VideoService.record_view(db, video_id)
    return {"message": "View recorded"}
