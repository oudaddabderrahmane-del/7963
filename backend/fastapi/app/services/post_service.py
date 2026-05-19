"""
Post service for handling post-related operations.
"""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models import Post, User, Like
from app.schemas import PostCreate, PostUpdate, PostResponse
from fastapi import HTTPException, status
import logging

logger = logging.getLogger(__name__)


class PostService:
    """Service for post operations."""
    
    @staticmethod
    async def create_post(
        db: AsyncSession,
        user_id: int,
        post_create: PostCreate
    ) -> Post:
        """Create a new post."""
        db_post = Post(
            author_id=user_id,
            title=post_create.title,
            content=post_create.content,
            image_url=post_create.image_url,
            video_url=post_create.video_url,
            is_published=True,
        )
        db.add(db_post)
        await db.commit()
        await db.refresh(db_post)
        
        logger.info(f"Created post {db_post.id} by user {user_id}")
        return db_post
    
    @staticmethod
    async def get_post(db: AsyncSession, post_id: int) -> Post:
        """Get post by ID."""
        result = await db.execute(select(Post).where(Post.id == post_id))
        post = result.scalar_one_or_none()
        
        if not post:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Post not found"
            )
        return post
    
    @staticmethod
    async def get_user_posts(
        db: AsyncSession,
        user_id: int,
        skip: int = 0,
        limit: int = 10
    ) -> list:
        """Get all posts by a user."""
        result = await db.execute(
            select(Post)
            .where(Post.author_id == user_id, Post.is_published == True)
            .offset(skip)
            .limit(limit)
            .order_by(Post.created_at.desc())
        )
        return result.scalars().all()
    
    @staticmethod
    async def get_feed(
        db: AsyncSession,
        user_id: int,
        skip: int = 0,
        limit: int = 20
    ) -> list:
        """Get feed for user (posts from followed users)."""
        user_result = await db.execute(
            select(User).where(User.id == user_id)
        )
        user = user_result.scalar_one_or_none()
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        following_ids = [u.id for u in user.following] + [user_id]
        
        result = await db.execute(
            select(Post)
            .where(Post.author_id.in_(following_ids), Post.is_published == True)
            .offset(skip)
            .limit(limit)
            .order_by(Post.created_at.desc())
        )
        return result.scalars().all()
    
    @staticmethod
    async def update_post(
        db: AsyncSession,
        post_id: int,
        user_id: int,
        post_update: PostUpdate
    ) -> Post:
        """Update post."""
        post = await PostService.get_post(db, post_id)
        
        if post.author_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to update this post"
            )
        
        update_data = post_update.dict(exclude_unset=True)
        for key, value in update_data.items():
            setattr(post, key, value)
        
        db.add(post)
        await db.commit()
        await db.refresh(post)
        
        logger.info(f"Updated post {post_id}")
        return post
    
    @staticmethod
    async def delete_post(
        db: AsyncSession,
        post_id: int,
        user_id: int
    ) -> bool:
        """Delete post."""
        post = await PostService.get_post(db, post_id)
        
        if post.author_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to delete this post"
            )
        
        await db.delete(post)
        await db.commit()
        
        logger.info(f"Deleted post {post_id}")
        return True
    
    @staticmethod
    async def like_post(
        db: AsyncSession,
        post_id: int,
        user_id: int
    ) -> bool:
        """Like a post."""
        post = await PostService.get_post(db, post_id)
        
        # Check if already liked
        result = await db.execute(
            select(Like).where(
                Like.post_id == post_id,
                Like.user_id == user_id
            )
        )
        if result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Post already liked"
            )
        
        like = Like(post_id=post_id, user_id=user_id)
        db.add(like)
        await db.commit()
        
        logger.info(f"User {user_id} liked post {post_id}")
        return True
    
    @staticmethod
    async def unlike_post(
        db: AsyncSession,
        post_id: int,
        user_id: int
    ) -> bool:
        """Unlike a post."""
        result = await db.execute(
            select(Like).where(
                Like.post_id == post_id,
                Like.user_id == user_id
            )
        )
        like = result.scalar_one_or_none()
        
        if not like:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Like not found"
            )
        
        await db.delete(like)
        await db.commit()
        
        logger.info(f"User {user_id} unliked post {post_id}")
        return True
