from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, Query, Path, Body
from sqlalchemy import select, func, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import db, get_db, get_readonly_db
from app.core.redis_manager import redis_manager
from app.core.elasticsearch_manager import es_manager, query_builder
from app.core.pickle_engine import pickle_engine
from app.models.vehicle import Vehicle
from app.utils.pagination import PageParams, paginate
from app.utils.serializers import serialize_row, serialize_rows
from app.utils.compression import json_response

router = APIRouter(prefix="/api/v1/vehicles", tags=["vehicles"])


@router.get("")
async def list_vehicles(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    make: Optional[str] = None,
    model: Optional[str] = None,
    year_min: Optional[int] = None,
    year_max: Optional[int] = None,
    price_min: Optional[float] = None,
    price_max: Optional[float] = None,
    body_type: Optional[str] = None,
    drivetrain: Optional[str] = None,
    fuel_type: Optional[str] = None,
    min_hp: Optional[int] = None,
    is_electric: Optional[bool] = None,
    sort: Optional[str] = "popularity_score",
    order: Optional[str] = "desc",
):
    cache_key = f"vehicles:list:{page}:{size}:{make}:{model}:{sort}"
    cached = await redis_manager.get("api", cache_key)
    if cached:
        return json_response(cached)

    query = select(Vehicle).where(Vehicle.is_active == True)

    if make:
        query = query.where(Vehicle.make.ilike(f"%{make}%"))
    if model:
        query = query.where(Vehicle.model.ilike(f"%{model}%"))
    if year_min:
        query = query.where(Vehicle.year >= year_min)
    if year_max:
        query = query.where(Vehicle.year <= year_max)
    if price_min:
        query = query.where(Vehicle.msrp >= price_min)
    if price_max:
        query = query.where(Vehicle.msrp <= price_max)
    if body_type:
        query = query.where(Vehicle.body_type == body_type)
    if drivetrain:
        query = query.where(Vehicle.drivetrain == drivetrain)
    if fuel_type:
        query = query.where(Vehicle.fuel_type == fuel_type)
    if min_hp:
        query = query.where(Vehicle.horsepower >= min_hp)
    if is_electric is not None:
        query = query.where(Vehicle.is_electric == is_electric)

    sort_col = getattr(Vehicle, sort, Vehicle.popularity_score)
    if order == "desc":
        query = query.order_by(sort_col.desc())
    else:
        query = query.order_by(sort_col.asc())

    result = await db.paginate(query, page=page, page_size=size)
    items = serialize_rows(result["items"])

    response_data = paginate(items, result["total"], PageParams(page=page, size=size)).to_dict()
    await redis_manager.set("api", cache_key, response_data)
    return json_response(response_data)


@router.get("/{vehicle_id}")
async def get_vehicle(vehicle_id: str = Path(...)):
    cached = await pickle_engine.get_async("cars", vehicle_id)
    if cached:
        return json_response(cached)

    row = await db.fetch_one(
        Vehicle.__table__.select().where(Vehicle.id == vehicle_id)
    )
    if not row:
        raise HTTPException(status_code=404, detail="Vehicle not found")

    data = serialize_row(row)
    await pickle_engine.set_async("cars", vehicle_id, data)
    return json_response(data)


@router.get("/search/elastic")
async def search_vehicles_es(
    q: str = Query(..., min_length=1),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    make: Optional[str] = None,
    year_min: Optional[int] = None,
    year_max: Optional[int] = None,
    price_min: Optional[float] = None,
    price_max: Optional[float] = None,
    body_type: Optional[str] = None,
):
    filters = {}
    if make:
        filters["make"] = make
    if year_min or year_max:
        filters["year"] = {}
        if year_min:
            filters["year"]["gte"] = year_min
        if year_max:
            filters["year"]["lte"] = year_max
    if price_min or price_max:
        filters["price"] = {}
        if price_min:
            filters["price"]["gte"] = price_min
        if price_max:
            filters["price"]["lte"] = price_max
    if body_type:
        filters["subcategory"] = body_type

    result = await es_manager.search_vehicles(q, filters, page, size)
    hits = result.get("hits", {})
    return json_response({
        "items": [
            {
                "id": hit["_source"].get("id", hit["_id"]),
                "score": hit["_score"],
                **hit["_source"],
            }
            for hit in hits.get("hits", [])
        ],
        "total": hits.get("total", {}).get("value", 0),
        "page": page,
        "size": size,
    })


@router.get("/autocomplete/make")
async def autocomplete_make(q: str = Query(..., min_length=1)):
    suggestions = await es_manager.autocomplete("vehicles", "make.autocomplete", q)
    return json_response({"suggestions": suggestions})


@router.get("/autocomplete/model")
async def autocomplete_model(q: str = Query(..., min_length=1), make: Optional[str] = None):
    suggestions = await es_manager.autocomplete("vehicles", "model.autocomplete", q)
    return json_response({"suggestions": suggestions})


@router.get("/stats/by-make")
async def vehicles_by_make():
    rows = await db.fetch_all(
        select(Vehicle.make, func.count().label("count"))
        .where(Vehicle.is_active == True)
        .group_by(Vehicle.make)
        .order_by(func.count().desc())
        .limit(50)
    )
    return json_response([{"make": r.make, "count": r.count} for r in rows])


@router.get("/stats/by-body-type")
async def vehicles_by_body_type():
    rows = await db.fetch_all(
        select(Vehicle.body_type, func.count().label("count"))
        .where(Vehicle.is_active == True)
        .group_by(Vehicle.body_type)
        .order_by(func.count().desc())
    )
    return json_response([{"body_type": r.body_type, "count": r.count} for r in rows if r.body_type])
