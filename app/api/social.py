from typing import Optional
from fastapi import APIRouter, HTTPException, Query, Path
from sqlalchemy import select, func

from app.core.database import db
from app.core.redis_manager import redis_manager
from app.models.social import SocialPost, SocialComment, SocialLike
from app.models.user import UserFollow
from app.services.social_feed import social_feed_service
from app.utils.pagination import PageParams, paginate
from app.utils.serializers import serialize_rows
from app.utils.compression import json_response
from app.core.elasticsearch_manager import es_manager

router = APIRouter(prefix="/api/v1/social", tags=["social"])


@router.get("/feed")
async def get_feed(
    user_id: Optional[str] = Query(None),
    feed_type: str = Query("trending"),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
):
    result = await social_feed_service.get_feed(user_id, feed_type, page, size)
    return json_response(result)


@router.get("/posts/{post_id}")
async def get_post(post_id: str = Path(...)):
    row = await db.fetch_one(
        SocialPost.__table__.select().where(SocialPost.id == post_id)
    )
    if not row:
        raise HTTPException(status_code=404, detail="Post not found")
    return json_response(serialize_rows([row])[0])


@router.get("/posts/{post_id}/comments")
async def get_post_comments(
    post_id: str = Path(...),
    page: int = Query(1, ge=1),
    size: int = Query(20, le=100),
):
    rows = await db.fetch_all(
        select(SocialComment)
        .where(SocialComment.post_id == post_id, SocialComment.parent_id.is_(None))
        .order_by(SocialComment.created_at.desc())
        .offset((page - 1) * size).limit(size)
    )
    total = await db.scalar(
        select(func.count()).where(SocialComment.post_id == post_id)
    )
    return json_response(
        paginate(serialize_rows(rows), total or 0, PageParams(page=page, size=size)).to_dict()
    )


@router.post("/posts")
async def create_post(post_data: dict):
    result = await social_feed_service.create_post(post_data)
    if not result:
        raise HTTPException(status_code=400, detail="Failed to create post")
    return json_response(result, status_code=201)


@router.get("/users/{user_id}/posts")
async def get_user_posts(
    user_id: str = Path(...),
    page: int = Query(1, ge=1),
    size: int = Query(20, le=100),
):
    return json_response(
        await social_feed_service.get_user_posts(user_id, page, size)
    )


@router.get("/users/{user_id}/following")
async def get_following(user_id: str = Path(...)):
    rows = await db.fetch_all(
        select(UserFollow.following_id).where(UserFollow.follower_id == user_id)
    )
    return json_response({"following": [str(r.following_id) for r in rows]})


@router.get("/users/{user_id}/followers")
async def get_followers(user_id: str = Path(...)):
    rows = await db.fetch_all(
        select(UserFollow.follower_id).where(UserFollow.following_id == user_id)
    )
    return json_response({"followers": [str(r.follower_id) for r in rows]})


@router.get("/search/elastic")
async def search_social(
    q: str = Query(..., min_length=1),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
):
    es_query = {
        "multi_match": {
            "query": q,
            "fields": ["content^3", "tags"],
            "fuzziness": "AUTO",
        }
    }
    result = await es_manager.search("social_posts", es_query, size=size, from_=(page - 1) * size)
    hits = result.get("hits", {})
    return json_response({
        "items": [{"id": hit["_source"].get("id", hit["_id"]), "score": hit["_score"], **hit["_source"]} for hit in hits.get("hits", [])],
        "total": hits.get("total", {}).get("value", 0),
    })
