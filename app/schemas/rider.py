from datetime import datetime
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, Field


class RiderProfileCreate(BaseModel):
    category: str = Field(default="racing", max_length=100)
    bio: Optional[str] = None
    team: Optional[str] = None
    nationality: Optional[str] = None
    birth_date: Optional[str] = None


class RiderProfileResponse(BaseModel):
    id: UUID
    user_id: UUID
    category: str
    bio: Optional[str] = None
    team: Optional[str] = None
    nationality: Optional[str] = None
    birth_date: Optional[str] = None
    rider_score: float = 0.0
    consistency_score: float = 0.0
    speed_score: float = 0.0
    smoothness_score: float = 0.0
    precision_score: float = 0.0
    total_races: int = 0
    wins: int = 0
    podiums: int = 0
    is_available: bool = True
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class RiderCVResponse(BaseModel):
    id: UUID
    user_id: UUID
    full_name: str
    nationality: Optional[str] = None
    date_of_birth: Optional[str] = None
    category: str
    team: Optional[str] = None
    bio: Optional[str] = None
    achievements: Optional[list] = None
    experience: Optional[list] = None
    equipment: Optional[list] = None
    social_links: Optional[dict] = None
    stats: Optional[dict] = None
    is_public: bool = True

    class Config:
        from_attributes = True


class RiderSearchParams(BaseModel):
    category: Optional[str] = None
    country: Optional[str] = None
    min_score: Optional[float] = Field(None, ge=0, le=100)
    max_score: Optional[float] = Field(None, ge=0, le=100)
    min_age: Optional[int] = None
    max_age: Optional[int] = None
    team: Optional[str] = None
    is_available: Optional[bool] = None
    sort_by: str = Field(default="rider_score", pattern="^(rider_score|consistency_score|speed_score|smoothness_score|precision_score|followers|wins)$")
    sort_order: str = Field(default="desc", pattern="^(asc|desc)$")
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)
