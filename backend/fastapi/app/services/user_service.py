"""
User service for handling user-related operations.
"""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_
from app.models import User
from app.schemas import UserCreate, UserUpdate, UserResponse
from app.core.security import hash_password, verify_password
from fastapi import HTTPException, status
import logging

logger = logging.getLogger(__name__)


class UserService:
    """Service for user operations."""
    
    @staticmethod
    async def create_user(db: AsyncSession, user_create: UserCreate) -> User:
        """Create a new user."""
        # Check if user already exists
        existing_user = await db.execute(
            select(User).where(
                or_(
                    User.email == user_create.email,
                    User.username == user_create.username
                )
            )
        )
        if existing_user.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="User with this email or username already exists"
            )
        
        # Create new user
        db_user = User(
            username=user_create.username,
            email=user_create.email,
            full_name=user_create.full_name,
            hashed_password=hash_password(user_create.password),
        )
        db.add(db_user)
        await db.commit()
        await db.refresh(db_user)
        
        logger.info(f"Created new user: {db_user.username}")
        return db_user
    
    @staticmethod
    async def get_user_by_id(db: AsyncSession, user_id: int) -> User:
        """Get user by ID."""
        result = await db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        return user
    
    @staticmethod
    async def get_user_by_email(db: AsyncSession, email: str) -> User:
        """Get user by email."""
        result = await db.execute(select(User).where(User.email == email))
        return result.scalar_one_or_none()
    
    @staticmethod
    async def get_user_by_username(db: AsyncSession, username: str) -> User:
        """Get user by username."""
        result = await db.execute(select(User).where(User.username == username))
        return result.scalar_one_or_none()
    
    @staticmethod
    async def authenticate_user(
        db: AsyncSession,
        username: str,
        password: str
    ) -> User:
        """Authenticate user with username and password."""
        user = await UserService.get_user_by_username(db, username)
        
        if not user or not verify_password(password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials"
            )
        
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User account is inactive"
            )
        
        return user
    
    @staticmethod
    async def update_user(
        db: AsyncSession,
        user_id: int,
        user_update: UserUpdate
    ) -> User:
        """Update user information."""
        user = await UserService.get_user_by_id(db, user_id)
        
        update_data = user_update.dict(exclude_unset=True)
        for key, value in update_data.items():
            setattr(user, key, value)
        
        db.add(user)
        await db.commit()
        await db.refresh(user)
        
        logger.info(f"Updated user: {user.username}")
        return user
    
    @staticmethod
    async def delete_user(db: AsyncSession, user_id: int) -> bool:
        """Delete user."""
        user = await UserService.get_user_by_id(db, user_id)
        
        await db.delete(user)
        await db.commit()
        
        logger.info(f"Deleted user: {user.username}")
        return True
    
    @staticmethod
    async def follow_user(
        db: AsyncSession,
        follower_id: int,
        following_id: int
    ) -> bool:
        """Follow a user."""
        if follower_id == following_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot follow yourself"
            )
        
        follower = await UserService.get_user_by_id(db, follower_id)
        following = await UserService.get_user_by_id(db, following_id)
        
        if following not in follower.following:
            follower.following.append(following)
            db.add(follower)
            await db.commit()
            logger.info(f"User {follower_id} followed user {following_id}")
        
        return True
    
    @staticmethod
    async def unfollow_user(
        db: AsyncSession,
        follower_id: int,
        following_id: int
    ) -> bool:
        """Unfollow a user."""
        follower = await UserService.get_user_by_id(db, follower_id)
        following = await UserService.get_user_by_id(db, following_id)
        
        if following in follower.following:
            follower.following.remove(following)
            db.add(follower)
            await db.commit()
            logger.info(f"User {follower_id} unfollowed user {following_id}")
        
        return True
