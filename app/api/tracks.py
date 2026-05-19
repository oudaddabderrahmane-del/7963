from typing import Optional
from fastapi import APIRouter, HTTPException, Query, Path
from sqlalchemy import select, func

from app.core.database import db
from app.core.redis_manager import redis_manager
from app.core.elasticsearch_manager import es_manager
from app.core.pickle_engine import pickle_engine
from app.models.track import Track
from app.utils.pagination import PageParams, paginate
from app.utils.serializers import serialize_rows
from app.utils.compression import json_response

router = APIRouter(prefix="/api/v1/tracks", tags=["tracks"])


@router.get("")
async def list_tracks(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    country: Optional[str] = None,
    track_type: Optional[str] = None,
    difficulty: Optional[str] = None,
    surface_type: Optional[str] = None,
    sort: Optional[str] = "popularity_score",
    order: Optional[str] = "desc",
):
    cache_key = f"tracks:list:{page}:{size}:{country}:{track_type}"
    cached = await redis_manager.get("api", cache_key)
    if cached:
        return json_response(cached)

    query = select(Track).where(Track.is_active == True)

    if country:
        query = query.where(Track.country.ilike(f"%{country}%"))
    if track_type:
        query = query.where(Track.track_type == track_type)
    if difficulty:
        query = query.where(Track.difficulty == difficulty)
    if surface_type:
        query = query.where(Track.surface_type == surface_type)

    sort_col = getattr(Track, sort, Track.popularity_score)
    query = query.order_by(sort_col.desc() if order == "desc" else sort_col.asc())

    result = await db.paginate(query, page=page, page_size=size)
    items = serialize_rows(result["items"])
    response_data = paginate(items, result["total"], PageParams(page=page, size=size)).to_dict()
    await redis_manager.set("api", cache_key, response_data)
    return json_response(response_data)


@router.get("/{track_id}")
async def get_track(track_id: str = Path(...)):
    cached = await pickle_engine.get_async("tracks", track_id)
    if cached:
        return json_response(cached)

    row = await db.fetch_one(
        Track.__table__.select().where(Track.id == track_id)
    )
    if not row:
        raise HTTPException(status_code=404, detail="Track not found")

    data = serialize_rows([row])[0]
    await pickle_engine.set_async("tracks", track_id, data)
    return json_response(data)


@router.get("/search/nearby")
async def tracks_nearby(
    lat: float = Query(...),
    lon: float = Query(...),
    radius_km: float = Query(50),
    limit: int = Query(20, le=100),
):
    rows = await db.fetch_all(
        select(Track).where(
            Track.is_active == True,
            func.acos(
                func.sin(func.radians(lat)) * func.sin(func.radians(Track.latitude)) +
                func.cos(func.radians(lat)) * func.cos(func.radians(Track.latitude)) *
                func.cos(func.radians(Track.longitude) - func.radians(lon))
            ) * 6371 <= radius_km
        ).order_by(Track.popularity_score.desc()).limit(limit)
    )
    return json_response(serialize_rows(rows))
