from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Path
from sqlalchemy import select, func

from app.core.database import db
from app.core.redis_manager import redis_manager
from app.core.elasticsearch_manager import es_manager
from app.core.pickle_engine import pickle_engine
from app.models.motorcycle import Motorcycle
from app.utils.pagination import PageParams, paginate
from app.utils.serializers import serialize_rows
from app.utils.compression import json_response

router = APIRouter(prefix="/api/v1/motorcycles", tags=["motorcycles"])


@router.get("")
async def list_motorcycles(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    make: Optional[str] = None,
    category: Optional[str] = None,
    year_min: Optional[int] = None,
    year_max: Optional[int] = None,
    is_electric: Optional[bool] = None,
    sort: Optional[str] = "popularity_score",
    order: Optional[str] = "desc",
):
    cache_key = f"motorcycles:list:{page}:{size}:{make}:{category}"
    cached = await redis_manager.get("api", cache_key)
    if cached:
        return json_response(cached)

    query = select(Motorcycle).where(Motorcycle.is_active == True)

    if make:
        query = query.where(Motorcycle.make.ilike(f"%{make}%"))
    if category:
        query = query.where(Motorcycle.category == category)
    if year_min:
        query = query.where(Motorcycle.year >= year_min)
    if year_max:
        query = query.where(Motorcycle.year <= year_max)
    if is_electric is not None:
        query = query.where(Motorcycle.is_electric == is_electric)

    sort_col = getattr(Motorcycle, sort, Motorcycle.popularity_score)
    query = query.order_by(sort_col.desc() if order == "desc" else sort_col.asc())

    result = await db.paginate(query, page=page, page_size=size)
    items = serialize_rows(result["items"])
    response_data = paginate(items, result["total"], PageParams(page=page, size=size)).to_dict()
    await redis_manager.set("api", cache_key, response_data)
    return json_response(response_data)


@router.get("/{motorcycle_id}")
async def get_motorcycle(motorcycle_id: str = Path(...)):
    cached = await pickle_engine.get_async("motorcycles", motorcycle_id)
    if cached:
        return json_response(cached)

    row = await db.fetch_one(
        Motorcycle.__table__.select().where(Motorcycle.id == motorcycle_id)
    )
    if not row:
        raise HTTPException(status_code=404, detail="Motorcycle not found")

    data = serialize_rows([row])[0]
    await pickle_engine.set_async("motorcycles", motorcycle_id, data)
    return json_response(data)


@router.get("/search/elastic")
async def search_motorcycles_es(
    q: str = Query(..., min_length=1),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
):
    es_query = {
        "bool": {
            "must": [
                {"multi_match": {"query": q, "fields": ["make^3", "model^3", "description"], "fuzziness": "AUTO"}}
            ]
        }
    }
    result = await es_manager.search("motorcycles", es_query, size=size, from_=(page - 1) * size)
    hits = result.get("hits", {})
    return json_response({
        "items": [{"id": hit["_source"].get("id", hit["_id"]), "score": hit["_score"], **hit["_source"]} for hit in hits.get("hits", [])],
        "total": hits.get("total", {}).get("value", 0),
    })


@router.get("/stats/by-category")
async def motorcycles_by_category():
    rows = await db.fetch_all(
        select(Motorcycle.category, func.count().label("count"))
        .where(Motorcycle.is_active == True, Motorcycle.category.isnot(None))
        .group_by(Motorcycle.category)
        .order_by(func.count().desc())
    )
    return json_response([{"category": r.category, "count": r.count} for r in rows])
