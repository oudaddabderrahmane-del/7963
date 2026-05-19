from typing import Optional
from fastapi import APIRouter, HTTPException, Query, Path
from sqlalchemy import select, func

from app.core.database import db
from app.core.redis_manager import redis_manager
from app.core.elasticsearch_manager import es_manager
from app.models.news import NewsArticle
from app.utils.pagination import PageParams, paginate
from app.utils.serializers import serialize_rows
from app.utils.compression import json_response

router = APIRouter(prefix="/api/v1/news", tags=["news"])


@router.get("")
async def list_news(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    category: Optional[str] = None,
    source: Optional[str] = None,
    is_breaking: Optional[bool] = None,
    sort: Optional[str] = "published_at",
    order: Optional[str] = "desc",
):
    cache_key = f"news:list:{page}:{size}:{category}:{is_breaking}:{sort}"
    cached = await redis_manager.get("api", cache_key)
    if cached:
        return json_response(cached)

    query = select(NewsArticle)

    if category:
        query = query.where(NewsArticle.category == category)
    if source:
        query = query.where(NewsArticle.source == source)
    if is_breaking is not None:
        query = query.where(NewsArticle.is_breaking == is_breaking)

    sort_col = getattr(NewsArticle, sort, NewsArticle.published_at)
    query = query.order_by(sort_col.desc() if order == "desc" else sort_col.asc())

    result = await db.paginate(query, page=page, page_size=size)
    items = serialize_rows(result["items"])
    response_data = paginate(items, result["total"], PageParams(page=page, size=size)).to_dict()
    await redis_manager.set("api", cache_key, response_data)
    return json_response(response_data)


@router.get("/{article_id}")
async def get_article(article_id: str = Path(...)):
    row = await db.fetch_one(
        NewsArticle.__table__.select().where(NewsArticle.id == article_id)
    )
    if not row:
        raise HTTPException(status_code=404, detail="Article not found")

    await db.execute(
        NewsArticle.__table__.update()
        .where(NewsArticle.id == article_id)
        .values(view_count=NewsArticle.view_count + 1)
    )
    return json_response(serialize_rows([row])[0])


@router.get("/breaking/latest")
async def breaking_news(limit: int = Query(10, le=50)):
    rows = await db.fetch_all(
        select(NewsArticle)
        .where(NewsArticle.is_breaking == True)
        .order_by(NewsArticle.published_at.desc())
        .limit(limit)
    )
    return json_response(serialize_rows(rows))


@router.get("/featured/latest")
async def featured_news(limit: int = Query(10, le=50)):
    rows = await db.fetch_all(
        select(NewsArticle)
        .where(NewsArticle.is_featured == True)
        .order_by(NewsArticle.published_at.desc())
        .limit(limit)
    )
    return json_response(serialize_rows(rows))


@router.get("/search/elastic")
async def search_news_es(
    q: str = Query(..., min_length=1),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    category: Optional[str] = None,
):
    filters = {}
    if category:
        filters["category"] = category

    es_query = {
        "multi_match": {
            "query": q,
            "fields": ["title^3", "summary^2", "content", "tags"],
            "fuzziness": "AUTO",
        }
    }
    if filters:
        filter_terms = [{"term": {k: v}} for k, v in filters.items()]
        es_query = {"bool": {"must": es_query, "filter": filter_terms}}

    result = await es_manager.search("news_articles", es_query, size=size, from_=(page - 1) * size)
    hits = result.get("hits", {})
    return json_response({
        "items": [{"id": hit["_source"].get("id", hit["_id"]), "score": hit["_score"], **hit["_source"]} for hit in hits.get("hits", [])],
        "total": hits.get("total", {}).get("value", 0),
    })
