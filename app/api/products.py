from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query, Path
from sqlalchemy import select, func

from app.core.database import db
from app.core.redis_manager import redis_manager
from app.core.elasticsearch_manager import es_manager
from app.core.pickle_engine import pickle_engine
from app.models.product import Product, ProductCategory
from app.utils.pagination import PageParams, paginate
from app.utils.serializers import serialize_rows
from app.utils.compression import json_response

router = APIRouter(prefix="/api/v1/products", tags=["products"])


@router.get("")
async def list_products(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    category: Optional[str] = None,
    brand: Optional[str] = None,
    price_min: Optional[float] = None,
    price_max: Optional[float] = None,
    in_stock: Optional[bool] = None,
    sort: Optional[str] = "popularity_score",
    order: Optional[str] = "desc",
):
    cache_key = f"products:list:{page}:{size}:{category}:{brand}:{sort}"
    cached = await redis_manager.get("api", cache_key)
    if cached:
        return json_response(cached)

    query = select(Product).where(Product.is_active == True)

    if category:
        query = query.where(Product.category == category)
    if brand:
        query = query.where(Product.brand.ilike(f"%{brand}%"))
    if price_min:
        query = query.where(Product.price >= price_min)
    if price_max:
        query = query.where(Product.price <= price_max)
    if in_stock is not None:
        query = query.where(Product.is_in_stock == in_stock)

    sort_col = getattr(Product, sort, Product.popularity_score)
    query = query.order_by(sort_col.desc() if order == "desc" else sort_col.asc())

    result = await db.paginate(query, page=page, page_size=size)
    items = serialize_rows(result["items"])
    response_data = paginate(items, result["total"], PageParams(page=page, size=size)).to_dict()
    await redis_manager.set("api", cache_key, response_data)
    return json_response(response_data)


@router.get("/{product_id}")
async def get_product(product_id: str = Path(...)):
    cached = await pickle_engine.get_async("products", product_id)
    if cached:
        return json_response(cached)

    row = await db.fetch_one(
        Product.__table__.select().where(Product.id == product_id)
    )
    if not row:
        raise HTTPException(status_code=404, detail="Product not found")

    data = serialize_rows([row])[0]
    await pickle_engine.set_async("products", product_id, data)
    return json_response(data)


@router.get("/search/elastic")
async def search_products_es(
    q: str = Query(..., min_length=1),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    category: Optional[str] = None,
    brand: Optional[str] = None,
    price_min: Optional[float] = None,
    price_max: Optional[float] = None,
):
    filters = {}
    if category:
        filters["category"] = category
    if brand:
        filters["brand"] = brand
    if price_min or price_max:
        filters["price"] = {}
        if price_min:
            filters["price"]["gte"] = price_min
        if price_max:
            filters["price"]["lte"] = price_max

    result = await es_manager.search_products(q, filters, page, size)
    hits = result.get("hits", {})
    return json_response({
        "items": [{"id": hit["_source"].get("id", hit["_id"]), "score": hit["_score"], **hit["_source"]} for hit in hits.get("hits", [])],
        "total": hits.get("total", {}).get("value", 0),
    })


@router.get("/autocomplete/name")
async def autocomplete_product_name(q: str = Query(..., min_length=1)):
    suggestions = await es_manager.autocomplete("products", "name.autocomplete", q)
    return json_response({"suggestions": suggestions})


@router.get("/categories/tree")
async def product_categories():
    rows = await db.fetch_all(
        select(ProductCategory).where(ProductCategory.is_active == True)
        .order_by(ProductCategory.sort_order)
    )
    return json_response(serialize_rows(rows))
