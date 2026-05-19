"""
User routes for user profile and management.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.security import get_current_user
from app.schemas import UserResponse, UserUpdate
from app.services import UserService
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(user_id: int, db: AsyncSession = Depends(get_db)):
    """Get user profile by ID."""
    user = await UserService.get_user_by_id(db, user_id)
    return user


@router.put("/profile", response_model=UserResponse)
async def update_profile(
    user_update: UserUpdate,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update current user profile."""
    user_id = int(current_user["user_id"])
    user = await UserService.update_user(db, user_id, user_update)
    logger.info(f"User {user_id} updated their profile")
    return user


@router.post("/{user_id}/follow", status_code=status.HTTP_200_OK)
async def follow_user(
    user_id: int,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Follow a user."""
    follower_id = int(current_user["user_id"])
    await UserService.follow_user(db, follower_id, user_id)
    return {"message": f"Successfully followed user {user_id}"}


@router.post("/{user_id}/unfollow", status_code=status.HTTP_200_OK)
async def unfollow_user(
    user_id: int,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Unfollow a user."""
    follower_id = int(current_user["user_id"])
    await UserService.unfollow_user(db, follower_id, user_id)
    return {"message": f"Successfully unfollowed user {user_id}"}


@router.get("/{user_id}/followers", response_model=list)
async def get_followers(
    user_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """Get user's followers."""
    user = await UserService.get_user_by_id(db, user_id)
    return user.followers[skip:skip + limit]


@router.get("/{user_id}/following", response_model=list)
async def get_following(
    user_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """Get users that user is following."""
    user = await UserService.get_user_by_id(db, user_id)
    return user.following[skip:skip + limit]


@router.delete("/", status_code=status.HTTP_204_NO_CONTENT)
async def delete_account(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete user account."""
    user_id = int(current_user["user_id"])
    await UserService.delete_user(db, user_id)
    logger.info(f"User {user_id} deleted their account")
    return None
