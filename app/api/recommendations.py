from typing import Optional, List
from fastapi import APIRouter, HTTPException, Query, Path

from app.services.ai_recommender import recommender, TrendDetector
from app.services.search_engine import search_engine
from app.services.trending import trending_service
from app.core.redis_manager import redis_manager
from app.core.vector_store import embedding_service
from app.utils.compression import json_response

router = APIRouter(prefix="/api/v1/recommendations", tags=["recommendations"])


@router.get("/personalized")
async def get_personalized_recommendations(
    user_id: str = Query(...),
    item_type: str = Query("vehicles"),
    top_k: int = Query(20, le=50),
):
    results = await recommender.recommend_hybrid(user_id, item_type, top_k)
    return json_response({"recommendations": results, "type": "personalized"})


@router.get("/content-based")
async def get_content_based(
    user_id: str = Query(...),
    item_type: str = Query("vehicles"),
    top_k: int = Query(20, le=50),
):
    results = await recommender.recommend_content_based(user_id, item_type, top_k)
    return json_response({"recommendations": results, "type": "content_based"})


@router.get("/similar/{item_type}/{item_id}")
async def get_similar_items(
    item_type: str = Path(...),
    item_id: str = Path(...),
    top_k: int = Query(10, le=30),
):
    results = await recommender.recommend_similar(item_id, item_type, top_k)
    return json_response({"recommendations": results, "type": "similar"})


@router.get("/trending/{category}")
async def get_trending(
    category: str = Path(...),
    limit: int = Query(20, le=100),
    force_refresh: bool = Query(False),
):
    items = await trending_service.get_trending(category, limit, force_refresh)
    return json_response({"items": items, "category": category})


@router.get("/trending/topics")
async def get_trending_topics():
    topics = await trending_service.get_trending_topics()
    return json_response({"topics": topics})


@router.get("/semantic-search")
async def semantic_search(
    q: str = Query(..., min_length=1),
    top_k: int = Query(20, le=50),
):
    results = await search_engine.semantic_search(q, top_k)
    return json_response({"results": results, "query": q, "type": "semantic"})


@router.post("/embed")
async def embed_text(texts: List[str]):
    embeddings = await embedding_service.encode(texts)
    return json_response({
        "embeddings": embeddings.tolist(),
        "dimension": embeddings.shape[1] if len(embeddings.shape) > 1 else 0,
    })


@router.get("/stats")
async def recommendation_stats():
    return json_response(await recommender.get_stats())
