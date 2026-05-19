"""
Pydantic schemas for request/response validation.
"""

from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime


# User Schemas
class UserBase(BaseModel):
    username: str
    email: EmailStr
    full_name: Optional[str] = None


class UserCreate(UserBase):
    password: str


class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    bio: Optional[str] = None
    location: Optional[str] = None
    website: Optional[str] = None
    avatar_url: Optional[str] = None
    cover_url: Optional[str] = None


class UserResponse(UserBase):
    id: int
    is_active: bool
    is_verified: bool
    is_admin: bool
    bio: Optional[str]
    avatar_url: Optional[str]
    cover_url: Optional[str]
    location: Optional[str]
    website: Optional[str]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenRequest(BaseModel):
    username: str
    password: str


# Post Schemas
class PostBase(BaseModel):
    title: str
    content: str
    image_url: Optional[str] = None
    video_url: Optional[str] = None


class PostCreate(PostBase):
    pass


class PostUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    image_url: Optional[str] = None
    video_url: Optional[str] = None


class PostResponse(PostBase):
    id: int
    author_id: int
    is_published: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# Comment Schemas
class CommentBase(BaseModel):
    content: str


class CommentCreate(CommentBase):
    pass


class CommentResponse(CommentBase):
    id: int
    post_id: int
    author_id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# Vehicle Schemas
class VehicleBase(BaseModel):
    name: str
    model: str
    year: int
    type: str
    engine_type: Optional[str] = None
    power: Optional[float] = None
    torque: Optional[float] = None
    weight: Optional[float] = None


class VehicleCreate(VehicleBase):
    brand_id: int


class VehicleResponse(VehicleBase):
    id: int
    brand_id: int
    acceleration_0_100: Optional[float]
    top_speed: Optional[float]
    description: Optional[str]
    image_url: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True


# Brand Schemas
class BrandBase(BaseModel):
    name: str
    country: Optional[str] = None
    website: Optional[str] = None


class BrandCreate(BrandBase):
    pass


class BrandResponse(BrandBase):
    id: int
    logo_url: Optional[str]
    founded_year: Optional[int]
    description: Optional[str]
    
    class Config:
        from_attributes = True


# Track Schemas
class TrackBase(BaseModel):
    name: str
    country: str
    city: str
    type: Optional[str] = None


class TrackCreate(TrackBase):
    length: Optional[float] = None
    turns: Optional[int] = None


class TrackResponse(TrackBase):
    id: int
    length: Optional[float]
    turns: Optional[int]
    elevation_change: Optional[float]
    layout: Optional[str]
    image_url: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True


# Product Schemas
class ProductBase(BaseModel):
    name: str
    category: str
    price: float
    currency: str = "USD"


class ProductCreate(ProductBase):
    description: Optional[str] = None
    stock: int = 0


class ProductResponse(ProductBase):
    id: int
    description: Optional[str]
    stock: int
    image_url: Optional[str]
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


# Video Schemas
class VideoBase(BaseModel):
    title: str
    description: Optional[str] = None
    video_url: Optional[str] = None
    thumbnail_url: Optional[str] = None
    duration: Optional[int] = None
    video_type: Optional[str] = "upload"
    category: Optional[str] = None


class VideoCreate(VideoBase):
    pass


class VideoUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    video_url: Optional[str] = None
    thumbnail_url: Optional[str] = None
    category: Optional[str] = None


class VideoResponse(VideoBase):
    id: int
    user_id: int
    views: int
    is_published: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Livestream Schemas
class LivestreamBase(BaseModel):
    title: str
    category: str


class LivestreamCreate(LivestreamBase):
    description: Optional[str] = None
    thumbnail_url: Optional[str] = None


class LivestreamResponse(LivestreamBase):
    id: int
    author_id: int
    description: Optional[str]
    thumbnail_url: Optional[str]
    is_live: bool
    viewers: int
    created_at: datetime
    
    class Config:
        from_attributes = True


# Telemetry Schemas
class TelemetryBase(BaseModel):
    lap_time: Optional[float] = None
    top_speed: Optional[float] = None
    avg_speed: Optional[float] = None


class TelemetryCreate(TelemetryBase):
    track_id: Optional[int] = None
    vehicle_id: Optional[int] = None


class TelemetryResponse(TelemetryBase):
    id: int
    user_id: int
    track_id: Optional[int]
    vehicle_id: Optional[int]
    created_at: datetime
    
    class Config:
        from_attributes = True


# Engineering Project Schemas
class EngineeringProjectBase(BaseModel):
    title: str
    description: str
    category: str


class EngineeringProjectCreate(EngineeringProjectBase):
    image_url: Optional[str] = None
    documentation_url: Optional[str] = None


class EngineeringProjectResponse(EngineeringProjectBase):
    id: int
    author_id: int
    status: str
    image_url: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True
