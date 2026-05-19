"""
Vehicle and motorsport related routes.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.security import get_current_admin
from app.schemas import VehicleResponse, BrandResponse, TrackResponse, ProductResponse
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/vehicles", tags=["vehicles"])


@router.get("/", response_model=list)
async def list_vehicles(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """List all vehicles."""
    return {"message": "Vehicles list endpoint"}


@router.get("/{vehicle_id}", response_model=VehicleResponse)
async def get_vehicle(vehicle_id: int, db: AsyncSession = Depends(get_db)):
    """Get vehicle details."""
    return {"message": f"Vehicle {vehicle_id}"}


@router.get("/search", response_model=list)
async def search_vehicles(
    query: str = Query(..., min_length=1),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """Search vehicles by name or specifications."""
    return {"message": f"Search results for {query}"}


# Brands endpoint
brands_router = APIRouter(prefix="/brands", tags=["brands"])


@brands_router.get("/", response_model=list)
async def list_brands(db: AsyncSession = Depends(get_db)):
    """List all vehicle brands."""
    return {"message": "Brands list"}


@brands_router.get("/{brand_id}", response_model=BrandResponse)
async def get_brand(brand_id: int, db: AsyncSession = Depends(get_db)):
    """Get brand details."""
    return {"message": f"Brand {brand_id}"}


# Tracks endpoint
tracks_router = APIRouter(prefix="/tracks", tags=["tracks"])


@tracks_router.get("/", response_model=list)
async def list_tracks(db: AsyncSession = Depends(get_db)):
    """List all racing tracks."""
    return {"message": "Tracks list"}


@tracks_router.get("/{track_id}", response_model=TrackResponse)
async def get_track(track_id: int, db: AsyncSession = Depends(get_db)):
    """Get track details."""
    return {"message": f"Track {track_id}"}


@tracks_router.get("/search", response_model=list)
async def search_tracks(
    query: str = Query(..., min_length=1),
    db: AsyncSession = Depends(get_db)
):
    """Search tracks by name or location."""
    return {"message": f"Search results for {query}"}
