"""
Post routes for creating, reading, updating, and deleting posts.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.security import get_current_user
from app.schemas import PostCreate, PostUpdate, PostResponse
from app.services import PostService
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/posts", tags=["posts"])


@router.post("/", response_model=PostResponse, status_code=status.HTTP_201_CREATED)
async def create_post(
    post_create: PostCreate,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new post."""
    user_id = int(current_user["user_id"])
    post = await PostService.create_post(db, user_id, post_create)
    return post


@router.get("/{post_id}", response_model=PostResponse)
async def get_post(post_id: int, db: AsyncSession = Depends(get_db)):
    """Get a post by ID."""
    post = await PostService.get_post(db, post_id)
    return post


@router.get("/user/{user_id}", response_model=list)
async def get_user_posts(
    user_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=50),
    db: AsyncSession = Depends(get_db)
):
    """Get all posts by a user."""
    posts = await PostService.get_user_posts(db, user_id, skip, limit)
    return posts


@router.get("/feed", response_model=list)
async def get_feed(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get personalized feed for current user."""
    user_id = int(current_user["user_id"])
    posts = await PostService.get_feed(db, user_id, skip, limit)
    return posts


@router.put("/{post_id}", response_model=PostResponse)
async def update_post(
    post_id: int,
    post_update: PostUpdate,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update a post."""
    user_id = int(current_user["user_id"])
    post = await PostService.update_post(db, post_id, user_id, post_update)
    return post


@router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_post(
    post_id: int,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete a post."""
    user_id = int(current_user["user_id"])
    await PostService.delete_post(db, post_id, user_id)
    return None


@router.post("/{post_id}/like", status_code=status.HTTP_200_OK)
async def like_post(
    post_id: int,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Like a post."""
    user_id = int(current_user["user_id"])
    await PostService.like_post(db, post_id, user_id)
    return {"message": "Post liked successfully"}


@router.post("/{post_id}/unlike", status_code=status.HTTP_200_OK)
async def unlike_post(
    post_id: int,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Unlike a post."""
    user_id = int(current_user["user_id"])
    await PostService.unlike_post(db, post_id, user_id)
    return {"message": "Post unliked successfully"}
