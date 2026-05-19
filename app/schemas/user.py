from datetime import datetime
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    email: str = Field(..., max_length=255)
    display_name: Optional[str] = Field(None, max_length=100)
    avatar_url: Optional[str] = None
    role: str = Field(default="fan", pattern="^(fan|rider|company)$")


class UserResponse(BaseModel):
    id: UUID
    username: str
    email: str
    display_name: Optional[str] = None
    avatar_url: Optional[str] = None
    cover_url: Optional[str] = None
    role: str
    is_verified: bool = False
    is_creator: bool = False
    follower_count: int = 0
    following_count: int = 0
    bio: Optional[str] = None
    location: Optional[str] = None
    website_url: Optional[str] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class UserUpdate(BaseModel):
    display_name: Optional[str] = Field(None, max_length=100)
    bio: Optional[str] = None
    avatar_url: Optional[str] = None
    cover_url: Optional[str] = None
    location: Optional[str] = None
    website_url: Optional[str] = None
    social_links: Optional[dict] = None
    tags: Optional[list[str]] = None


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
