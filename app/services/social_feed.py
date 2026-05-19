import asyncio
import logging
from typing import (Any, Dict, List, Optional)
from datetime import datetime, timedelta

from app.config import settings
from app.core.redis_manager import redis_manager
from app.core.elasticsearch_manager import es_manager, query_builder
from app.models.social import SocialPost

logger = logging.getLogger("7963.social_feed")


class SocialFeedService:
    async def get_feed(self, user_id: Optional[str] = None,
                        feed_type: str = "trending",
                        page: int = 1,
                        size: int = 20) -> Dict:
        cache_key = f"feed:{feed_type}:{page}:{size}"
        if user_id:
            cache_key = f"feed:{user_id}:{feed_type}:{page}:{size}"
        cached = await redis_manager.get("social", cache_key)
        if cached:
            return cached

        query = None
        if feed_type == "trending":
            query = {
                "function_score": {
                    "query": {"match_all": {}},
                    "functions": [
                        {
                            "field_value_factor": {
                                "field": "engagement_score",
                                "factor": 1.0,
                                "modifier": "log1p",
                            }
                        },
                        {
                            "gauss": {
                                "created_at": {
                                    "origin": "now",
                                    "scale": "24h",
                                    "decay": 0.5,
                                }
                            }
                        },
                    ],
                    "score_mode": "multiply",
                    "boost_mode": "multiply",
                }
            }
        elif feed_type == "latest":
            query = {"match_all": {}}
        elif feed_type == "following" and user_id:
            following_ids = await self._get_following_ids(user_id)
            if following_ids:
                query = {
                    "terms": {
                        "user_id": following_ids
                    }
                }

        if query is None:
            query = {"match_all": {}}

        try:
            result = await es_manager.client.search(
                index="social_posts",
                body={
                    "query": query,
                    "sort": [
                        {"created_at": {"order": "desc"}}
                    ],
                },
                size=size,
                from_=(page - 1) * size,
            )

            items = []
            for hit in result.get("hits", {}).get("hits", []):
                source = hit["_source"]
                items.append({
                    "id": source.get("id", hit["_id"]),
                    "score": hit["_score"],
                    "source": source,
                })

            feed_result = {
                "items": items,
                "total": result.get("hits", {}).get("total", {}).get("value", 0),
                "page": page,
                "size": size,
                "feed_type": feed_type,
            }

            await redis_manager.set(
                "social", cache_key,
                feed_result, ttl=60
            )
            return feed_result

        except Exception as e:
            logger.error(f"Feed error: {e}")
            return {"items": [], "total": 0, "page": page, "size": size}

    async def get_user_posts(self, user_id: str,
                               page: int = 1,
                               size: int = 20) -> Dict:
        try:
            result = await es_manager.client.search(
                index="social_posts",
                body={
                    "query": {"term": {"user_id": user_id}},
                    "sort": [{"created_at": {"order": "desc"}}],
                },
                size=size,
                from_=(page - 1) * size,
            )
            items = []
            for hit in result.get("hits", {}).get("hits", []):
                source = hit["_source"]
                items.append({
                    "id": source.get("id", hit["_id"]),
                    "source": source,
                })
            return {
                "items": items,
                "total": result.get("hits", {}).get("total", {}).get("value", 0),
            }
        except Exception as e:
            logger.error(f"User posts error: {e}")
            return {"items": [], "total": 0}

    async def _get_following_ids(self, user_id: str) -> List[str]:
        cached = await redis_manager.get(
            "social", f"following:{user_id}"
        )
        if cached:
            return cached

        from app.core.database import db
        from app.models.user import UserFollow

        try:
            rows = await db.fetch_all(
                UserFollow.__table__.select()
                .where(UserFollow.follower_id == user_id)
            )
            following = [str(row.following_id) for row in rows]
            if following:
                await redis_manager.set(
                    "social", f"following:{user_id}",
                    following, ttl=300
                )
            return following
        except Exception as e:
            logger.error(f"Get following error: {e}")
            return []

    async def create_post(self, post_data: Dict) -> Optional[Dict]:
        from app.core.database import db
        from app.models.social import SocialPost

        try:
            async with db.get_session() as session:
                post = SocialPost(**post_data)
                session.add(post)
                await session.flush()
                post_id = str(post.id)

            await es_manager.index_document(
                "social_posts", post_id, post_data
            )
            await redis_manager.delete_pattern("social:feed:*")

            return {"id": post_id, **post_data}
        except Exception as e:
            logger.error(f"Create post error: {e}")
            return None


social_feed_service = SocialFeedService()
