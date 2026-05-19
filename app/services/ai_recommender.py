import asyncio
import logging
import time
from typing import (Any, Callable, Dict, List, Optional,
                    Tuple, TypeVar)
from collections import defaultdict
import numpy as np

from app.config import settings
from app.core.vector_store import vector_store, embedding_service
from app.core.redis_manager import redis_manager
from app.core.pickle_engine import pickle_engine

logger = logging.getLogger("7963.ai_recommender")


class AIRepresentation:
    def __init__(self, item_id: str, vector: List[float],
                 metadata: Dict[str, Any], score: float = 0.0):
        self.item_id = item_id
        self.vector = vector
        self.metadata = metadata
        self.score = score


class TrendDetector:
    def __init__(self, window_minutes: int = 60,
                 decay_factor: float = 0.95):
        self.window = window_minutes
        self.decay = decay_factor

    def compute_trend_score(self, recent_views: int,
                             recent_likes: int,
                             recent_shares: int,
                             recent_comments: int,
                             base_popularity: int) -> float:
        now = time.time()
        age_hours = 1.0
        engagement = (
            recent_views * 1.0 +
            recent_likes * 3.0 +
            recent_shares * 5.0 +
            recent_comments * 4.0
        )
        velocity = engagement / max(age_hours, 0.1)
        decay = self.decay ** (age_hours * 60)
        return (velocity * decay) + (base_popularity * 0.01)

    def exponential_smoothing(self, values: List[float],
                               alpha: float = 0.3) -> float:
        if not values:
            return 0.0
        smoothed = values[0]
        for v in values[1:]:
            smoothed = alpha * v + (1 - alpha) * smoothed
        return smoothed


class CollaborativeFilter:
    def __init__(self, similarity_threshold: float = 0.3,
                 max_neighbors: int = 50):
        self.threshold = similarity_threshold
        self.max_neighbors = max_neighbors

    def compute_user_similarity(self, user_a_ratings: Dict[str, float],
                                  user_b_ratings: Dict[str, float]) -> float:
        common = set(user_a_ratings.keys()) & set(user_b_ratings.keys())
        if len(common) < 3:
            return 0.0
        a_vals = np.array([user_a_ratings[k] for k in common])
        b_vals = np.array([user_b_ratings[k] for k in common])
        if np.linalg.norm(a_vals) == 0 or np.linalg.norm(b_vals) == 0:
            return 0.0
        return float(np.dot(a_vals, b_vals) / (
            np.linalg.norm(a_vals) * np.linalg.norm(b_vals)
        ))

    def predict_rating(self, user_id: str, item_id: str,
                        user_ratings: Dict[str, Dict[str, float]],
                        item_ratings: Dict[str, Dict[str, float]]) -> float:
        neighbors = []
        user_a_ratings = user_ratings.get(user_id, {})

        for other_user, other_ratings in user_ratings.items():
            if other_user == user_id:
                continue
            sim = self.compute_user_similarity(user_a_ratings, other_ratings)
            if sim > self.threshold:
                neighbors.append((other_user, sim))

        neighbors.sort(key=lambda x: x[1], reverse=True)
        neighbors = neighbors[:self.max_neighbors]

        if not neighbors:
            item_all_ratings = item_ratings.get(item_id, {})
            if item_all_ratings:
                return float(np.mean(list(item_all_ratings.values())))
            return 0.0

        numerator = 0.0
        denominator = 0.0
        for neighbor, sim in neighbors:
            rating = user_ratings.get(neighbor, {}).get(item_id, 0)
            if rating > 0:
                numerator += sim * rating
                denominator += abs(sim)

        return numerator / denominator if denominator > 0 else 0.0


class HybridRecommender:
    def __init__(self):
        self.trend_detector = TrendDetector()
        self.collaborative_filter = CollaborativeFilter()
        self._stats = {"recommendations_generated": 0, "avg_latency_ms": 0.0}
        self._total_latency = 0.0

    async def recommend_content_based(self, user_id: str,
                                       item_type: str,
                                       top_k: int = 20) -> List[Dict]:
        start = time.time()
        user_interactions = await self._get_user_interactions(user_id, item_type)
        if not user_interactions:
            return await self._get_trending(item_type, top_k)

        interaction_vectors = []
        interaction_meta = []
        for item_id in user_interactions:
            vec = await vector_store.get_vector(f"{item_type}:{item_id}")
            if vec is not None:
                interaction_vectors.append(vec)
                meta = {"item_id": item_id, "type": item_type}
                interaction_meta.append(meta)

        if not interaction_vectors:
            return await self._get_trending(item_type, top_k)

        user_profile = np.mean(interaction_vectors, axis=0)
        user_profile = user_profile / np.linalg.norm(user_profile)

        similar = await vector_store.search(
            user_profile.tolist(), top_k=top_k * 3
        )

        seen = set(user_interactions)
        results = []
        for result in similar:
            item_id = result["id"].split(":", 1)[1] if ":" in result["id"] else result["id"]
            if item_id not in seen:
                results.append({
                    "id": item_id,
                    "score": result["score"],
                    "metadata": result["metadata"],
                    "reason": "Because you interacted with similar content",
                })
                if len(results) >= top_k:
                    break

        self._update_stats(time.time() - start)
        return results or await self._get_trending(item_type, top_k)

    async def recommend_hybrid(self, user_id: str,
                                item_type: str,
                                top_k: int = 20) -> List[Dict]:
        content_based = await self.recommend_content_based(
            user_id, item_type, top_k
        )
        cache_key = f"rec:{user_id}:{item_type}"
        cached = await redis_manager.get("recommendations", cache_key)
        if cached:
            return cached[:top_k]

        if content_based:
            await redis_manager.set(
                "recommendations", cache_key,
                content_based,
                ttl=settings.redis_ttl_recommendations
            )
        return content_based[:top_k]

    async def recommend_similar(self, item_id: str,
                                  item_type: str,
                                  top_k: int = 10) -> List[Dict]:
        cache_key = f"similar:{item_type}:{item_id}"
        cached = await redis_manager.get("recommendations", cache_key)
        if cached:
            return cached[:top_k]

        vec = await vector_store.get_vector(f"{item_type}:{item_id}")
        if vec is None:
            return []

        similar = await vector_store.search(
            vec.tolist(), top_k=top_k + 1
        )

        results = []
        for result in similar:
            res_id = result["id"].split(":", 1)[1] if ":" in result["id"] else result["id"]
            if res_id != item_id:
                results.append({
                    "id": res_id,
                    "score": result["score"],
                    "metadata": result["metadata"],
                })
                if len(results) >= top_k:
                    break

        if results:
            await redis_manager.set(
                "recommendations", cache_key,
                results, ttl=settings.redis_ttl_recommendations
            )
        return results

    async def _get_user_interactions(self, user_id: str,
                                       item_type: str) -> List[str]:
        cached = await pickle_engine.get_async(
            "recommendations",
            f"user_interactions:{user_id}:{item_type}"
        )
        if cached:
            return list(cached)[:100]
        return []

    async def _get_trending(self, item_type: str,
                              top_k: int = 20) -> List[Dict]:
        cache_key = f"trending:{item_type}"
        cached = await redis_manager.get("trending", cache_key)
        if cached:
            return cached[:top_k]
        return []

    def _update_stats(self, elapsed: float):
        ms = elapsed * 1000
        self._stats["recommendations_generated"] += 1
        self._total_latency += ms
        self._stats["avg_latency_ms"] = (
            self._total_latency / self._stats["recommendations_generated"]
        )

    async def get_stats(self) -> Dict:
        return {**self._stats}


recommender = HybridRecommender()
