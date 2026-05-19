from typing import Optional
from fastapi import APIRouter, HTTPException, Query, Path
from sqlalchemy import select, func

from app.core.database import db
from app.core.redis_manager import redis_manager
from app.core.elasticsearch_manager import es_manager
from app.core.pickle_engine import pickle_engine
from app.models.video import Video
from app.utils.pagination import PageParams, paginate
from app.utils.serializers import serialize_rows
from app.utils.compression import json_response

router = APIRouter(prefix="/api/v1/videos", tags=["videos"])


@router.get("")
async def list_videos(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    category: Optional[str] = None,
    is_short: Optional[bool] = None,
    sort: Optional[str] = "engagement_score",
    order: Optional[str] = "desc",
):
    cache_key = f"videos:list:{page}:{size}:{category}:{is_short}:{sort}"
    cached = await redis_manager.get("api", cache_key)
    if cached:
        return json_response(cached)

    query = select(Video).where(Video.is_active == True)

    if category:
        query = query.where(Video.category == category)
    if is_short is not None:
        query = query.where(Video.is_short == is_short)

    sort_col = getattr(Video, sort, Video.engagement_score)
    query = query.order_by(sort_col.desc() if order == "desc" else sort_col.asc())

    result = await db.paginate(query, page=page, page_size=size)
    items = serialize_rows(result["items"])
    response_data = paginate(items, result["total"], PageParams(page=page, size=size)).to_dict()
    await redis_manager.set("api", cache_key, response_data, ttl=120)
    return json_response(response_data)


@router.get("/{video_id}")
async def get_video(video_id: str = Path(...)):
    cached = await pickle_engine.get_async("videos", video_id)
    if cached:
        return json_response(cached)

    row = await db.fetch_one(
        Video.__table__.select().where(Video.id == video_id)
    )
    if not row:
        raise HTTPException(status_code=404, detail="Video not found")

    await db.execute(
        Video.__table__.update()
        .where(Video.id == video_id)
        .values(view_count=Video.view_count + 1)
    )

    data = serialize_rows([row])[0]
    await pickle_engine.set_async("videos", video_id, data)
    return json_response(data)


@router.get("/search/elastic")
async def search_videos_es(
    q: str = Query(..., min_length=1),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    category: Optional[str] = None,
    is_short: Optional[bool] = None,
):
    filters = {}
    if category:
        filters["category"] = category
    if is_short is not None:
        filters["is_short"] = is_short

    result = await es_manager.search_videos(q, filters, page, size)
    hits = result.get("hits", {})
    return json_response({
        "items": [{"id": hit["_source"].get("id", hit["_id"]), "score": hit["_score"], **hit["_source"]} for hit in hits.get("hits", [])],
        "total": hits.get("total", {}).get("value", 0),
    })


@router.get("/short/feed")
async def short_video_feed(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=50),
):
    cache_key = f"shorts:feed:{page}:{size}"
    cached = await redis_manager.get("api", cache_key)
    if cached:
        return json_response(cached)

    rows = await db.fetch_all(
        select(Video).where(
            Video.is_active == True,
            Video.is_short == True
        ).order_by(Video.engagement_score.desc())
        .offset((page - 1) * size)
        .limit(size)
    )
    data = serialize_rows(rows)
    await redis_manager.set("api", cache_key, data, ttl=60)
    return json_response(data)
