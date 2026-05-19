import asyncio
import logging
import time
from typing import (Any, Dict, List, Optional, Tuple)
from collections import defaultdict
from datetime import datetime, timedelta

from app.config import settings
from app.core.redis_manager import redis_manager
from app.core.elasticsearch_manager import es_manager

logger = logging.getLogger("7963.trending")


class TrendingService:
    def __init__(self):
        self._decay_factor = settings.trending_decay_factor
        self._window = settings.trending_window_minutes
        self._stats = {"trending_computations": 0}

    async def get_trending(self, category: str,
                            limit: int = 20,
                            force_refresh: bool = False) -> List[Dict]:
        cache_key = f"trending:{category}"
        if not force_refresh:
            cached = await redis_manager.get("trending", cache_key)
            if cached:
                return cached[:limit]

        results = await self._compute_trending(category, limit)

        if results:
            await redis_manager.set(
                "trending", cache_key,
                results, ttl=settings.redis_ttl_trending
            )
        return results

    async def _compute_trending(self, category: str,
                                 limit: int = 20) -> List[Dict]:
        self._stats["trending_computations"] += 1
        now = time.time()
        cutoff = now - (self._window * 60)

        mapping = {
            "vehicles": ("vehicles", "popularity_score", "view_count"),
            "products": ("products", "popularity_score", "review_count"),
            "videos": ("videos", "view_count", "like_count"),
            "short_videos": ("videos", "view_count", "engagement_score"),
            "news": ("news_articles", "view_count", "like_count"),
            "projects": ("projects", "popularity_score", "stars_count"),
            "users": ("users", "follower_count", "post_count"),
        }

        index_info = mapping.get(category, (category, "popularity_score", "view_count"))
        index_name, primary_field, secondary_field = index_info

        try:
            body = {
                "size": limit,
                "query": {
                    "function_score": {
                        "query": {"match_all": {}},
                        "functions": [
                            {
                                "field_value_factor": {
                                    "field": primary_field,
                                    "factor": 1.0,
                                    "modifier": "log1p",
                                }
                            },
                            {
                                "field_value_factor": {
                                    "field": secondary_field,
                                    "factor": 0.5,
                                    "modifier": "log1p",
                                }
                            },
                            {
                                "gauss": {
                                    "created_at": {
                                        "origin": datetime.utcnow().isoformat(),
                                        "scale": f"{self._window}m",
                                        "decay": self._decay_factor,
                                    }
                                }
                            },
                        ],
                        "score_mode": "multiply",
                        "boost_mode": "multiply",
                    }
                },
                "_source": True,
            }

            result = await es_manager.client.search(
                index=index_name, body=body
            )

            items = []
            for hit in result.get("hits", {}).get("hits", []):
                source = hit["_source"]
                items.append({
                    "id": source.get("id", hit["_id"]),
                    "score": hit["_score"],
                    "source": source,
                })
            return items

        except Exception as e:
            logger.error(f"Trending compute error [{category}]: {e}")
            return []

    async def get_trending_topics(self) -> List[str]:
        cached = await redis_manager.get("trending", "topics")
        if cached:
            return cached

        topics = await self._aggregate_trending_tags()
        if topics:
            await redis_manager.set(
                "trending", "topics",
                topics, ttl=settings.redis_ttl_trending
            )
        return topics

    async def _aggregate_trending_tags(self, limit: int = 20) -> List[str]:
        tag_counts: Dict[str, int] = defaultdict(int)
        indices = ["vehicles", "products", "videos", "news_articles"]

        for index in indices:
            try:
                body = {
                    "size": 0,
                    "aggs": {
                        "popular_tags": {
                            "terms": {
                                "field": "tags",
                                "size": 20,
                                "order": {"_count": "desc"},
                            }
                        }
                    },
                    "query": {
                        "range": {
                            "created_at": {
                                "gte": f"now-{self._window}m",
                            }
                        }
                    },
                }
                result = await es_manager.client.search(
                    index=index, body=body
                )
                buckets = (
                    result.get("aggregations", {})
                    .get("popular_tags", {})
                    .get("buckets", [])
                )
                for bucket in buckets:
                    tag_counts[bucket["key"]] += bucket["doc_count"]
            except Exception:
                continue

        sorted_tags = sorted(
            tag_counts.items(), key=lambda x: x[1], reverse=True
        )
        return [tag for tag, count in sorted_tags[:limit]]

    async def record_interaction(self, item_type: str, item_id: str,
                                   interaction_type: str):
        key = f"interaction:{item_type}:{item_id}"
        pipe = redis_manager._redis.pipeline()
        now = int(time.time())
        minute_key = now // 60
        pipe.zincrby(
            f"trending:recent:{item_type}",
            1, item_id
        )
        pipe.expire(f"trending:recent:{item_type}", 3600)
        await pipe.execute()

    async def get_stats(self) -> Dict:
        return {**self._stats}


trending_service = TrendingService()
