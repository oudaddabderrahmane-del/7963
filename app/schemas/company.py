from datetime import datetime
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, Field


class CompanyProfileCreate(BaseModel):
    company_name: str = Field(..., max_length=200)
    industry: str = Field(default="motorsport", max_length=100)
    description: Optional[str] = None
    website: Optional[str] = None
    logo_url: Optional[str] = None
    size: Optional[str] = None
    headquarters: Optional[str] = None


class CompanyProfileResponse(BaseModel):
    id: UUID
    user_id: UUID
    company_name: str
    industry: str
    description: Optional[str] = None
    website: Optional[str] = None
    logo_url: Optional[str] = None
    size: Optional[str] = None
    headquarters: Optional[str] = None
    is_verified: bool = False
    follower_count: int = 0
    open_jobs_count: int = 0
    active_sponsorships: int = 0
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True
