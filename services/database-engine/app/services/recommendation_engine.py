import hashlib
import logging
import pickle
import random
import time
from collections import defaultdict
from typing import Any, Dict, List, Optional

from app.config import settings
from app.models.models import PopularItem, RecommendationItem, TrendingItem

logger = logging.getLogger(__name__)

_CATEGORY_WEIGHT = 0.3
_HP_WEIGHT = 0.2
_COUNTRY_WEIGHT = 0.1
_ERA_WEIGHT = 0.15
_TYPE_WEIGHT = 0.25


class RecommendationEngine:
    def __init__(self, redis_client=None) -> None:
        self._redis = redis_client
        self._cache_prefix = "rec:"
        self._datasets: Dict[str, List[dict]] = {}

    def build_recommendations(self, datasets: Dict[str, List[dict]]) -> None:
        self._datasets = datasets
        logger.info("Recommendations built from %d datasets", len(datasets))

    def get_similar_vehicles(self, vehicle_id: str, limit: int = 10,
                             dataset: str = "cars") -> List[RecommendationItem]:
        records = self._datasets.get(dataset, [])
        target = None
        for r in records:
            if str(r.get("id", "")) == vehicle_id:
                target = r
                break
        if not target:
            return []

        scored: List[tuple] = []
        for r in records:
            if str(r.get("id", "")) == vehicle_id:
                continue
            sim = self.compute_similarity(target, r)
            if sim > 0:
                scored.append((sim, r))

        scored.sort(key=lambda x: x[0], reverse=True)
        items: List[RecommendationItem] = []
        for score, rec in scored[:limit]:
            reasons = self._build_reasons(target, rec)
            items.append(RecommendationItem(
                id=str(rec.get("id", "")),
                type=str(rec.get("type", "vehicle")),
                score=round(score, 4),
                reasons=reasons,
            ))
        return items

    def get_recommendations_for_user(self, user_id: str, limit: int = 20) -> List[RecommendationItem]:
        cache_key = self._cache_prefix + f"user:{user_id}"
        if self._redis:
            try:
                cached = self._redis.get(cache_key)
                if cached:
                    return pickle.loads(cached)
            except Exception as exc:
                logger.warning("Redis error for user recs: %s", exc)

        all_items: List[RecommendationItem] = []
        for ds_name, records in self._datasets.items():
            for record in records:
                score = self._score_item(record)
                all_items.append(RecommendationItem(
                    id=str(record.get("id", "")),
                    type=record.get("type", ds_name.rstrip("s")),
                    score=round(score, 4),
                    reasons=["popular"],
                ))

        all_items.sort(key=lambda x: x.score, reverse=True)
        result = all_items[:limit]

        if self._redis:
            try:
                self._redis.setex(cache_key, settings.RECOMMENDATION_CACHE_TTL, pickle.dumps(result))
            except Exception as exc:
                logger.warning("Redis set error: %s", exc)
        return result

    def get_trending_scores(self, datasets: Dict[str, List[dict]]) -> List[TrendingItem]:
        now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        window_start = time.strftime(
            "%Y-%m-%dT%H:%M:%SZ",
            time.gmtime(time.time() - settings.TRENDING_WINDOW_HOURS * 3600),
        )
        trending: List[TrendingItem] = []

        for ds_name, records in datasets.items():
            for record in records:
                base_score = self._score_item(record)
                rarity_bonus = {"common": 0, "uncommon": 0.1, "rare": 0.2, "epic": 0.35, "legendary": 0.5}
                rarity = record.get("rarity", "common")
                velocity = base_score * rarity_bonus.get(rarity, 0)
                growth = velocity / max(base_score, 0.01)

                trending.append(TrendingItem(
                    id=str(record.get("id", "")),
                    type=record.get("type", ds_name.rstrip("s")),
                    score=round(base_score, 4),
                    velocity=round(velocity, 4),
                    growth_rate=round(growth, 4),
                    window_start=window_start,
                    window_end=now,
                ))

        trending.sort(key=lambda x: x.score, reverse=True)
        return trending

    def get_popular_items(self, datasets: Dict[str, List[dict]], limit: int = 50) -> List[PopularItem]:
        items: List[PopularItem] = []
        for ds_name, records in datasets.items():
            for record in records:
                score = self._score_item(record)
                items.append(PopularItem(
                    id=str(record.get("id", "")),
                    type=record.get("type", ds_name.rstrip("s")),
                    score=round(score, 4),
                    view_count=record.get("view_count", 0) if isinstance(record.get("view_count"), int) else int(hashlib.md5(str(record.get("id", "")).encode()).hexdigest(), 16) % 10000,
                    like_count=record.get("like_count", 0) if isinstance(record.get("like_count"), int) else int(hashlib.md5(str(record.get("id", "")).encode()).hexdigest(), 16) % 1000,
                    share_count=record.get("share_count", 0) if isinstance(record.get("share_count"), int) else int(hashlib.md5(str(record.get("id", "")).encode()).hexdigest(), 16) % 500,
                    period="all_time",
                ))
        items.sort(key=lambda x: x.score, reverse=True)
        return items[:limit]

    def compute_similarity(self, item_a: dict, item_b: dict) -> float:
        score = 0.0
        if item_a.get("category") and item_b.get("category") and \
           item_a["category"].lower() == item_b["category"].lower():
            score += _CATEGORY_WEIGHT

        hp_a = item_a.get("hp")
        hp_b = item_b.get("hp")
        if hp_a is not None and hp_b is not None and hp_a > 0 and hp_b > 0:
            hp_ratio = 1 - abs(hp_a - hp_b) / max(hp_a, hp_b)
            score += _HP_WEIGHT * hp_ratio

        if item_a.get("country") and item_b.get("country") and \
           item_a["country"].lower() == item_b["country"].lower():
            score += _COUNTRY_WEIGHT

        year_a = item_a.get("year")
        year_b = item_b.get("year")
        if year_a is not None and year_b is not None:
            era_diff = abs(year_a - year_b)
            era_sim = max(0, 1 - era_diff / 50)
            score += _ERA_WEIGHT * era_sim

        if item_a.get("vehicle_type") and item_b.get("vehicle_type") and \
           item_a["vehicle_type"].lower() == item_b["vehicle_type"].lower():
            score += _TYPE_WEIGHT
        elif item_a.get("type") and item_b.get("type") and \
                item_a["type"].lower() == item_b["type"].lower():
            score += _TYPE_WEIGHT

        return min(score, 1.0)

    def get_vehicle_of_the_day(self, datasets: Dict[str, List[dict]]) -> Optional[RecommendationItem]:
        today_key = time.strftime("%Y-%m-%d")
        seed = int(hashlib.md5(today_key.encode()).hexdigest(), 16)

        all_vehicles: List[dict] = []
        for ds_name, records in datasets.items():
            for r in records:
                if r.get("vehicle_type") in ("car", "motorcycle", "truck", "cycling"):
                    all_vehicles.append(r)

        if not all_vehicles:
            return None

        rng = random.Random(seed)
        candidates = sorted(all_vehicles, key=lambda x: self._score_item(x), reverse=True)[:50]
        chosen = rng.choice(candidates)
        score = self._score_item(chosen)
        return RecommendationItem(
            id=str(chosen.get("id", "")),
            type=chosen.get("type", "vehicle"),
            score=round(score, 4),
            reasons=["vehicle_of_the_day"],
        )

    def get_hot_picks(self, datasets: Dict[str, List[dict]], limit: int = 10) -> List[RecommendationItem]:
        trending = self.get_trending_scores(datasets)
        popular = self.get_popular_items(datasets, limit=50)

        trending_ids = {t.id for t in trending}
        hybrid: Dict[str, RecommendationItem] = {}

        for t in trending:
            hybrid[t.id] = RecommendationItem(
                id=t.id, type=t.type, score=t.score, reasons=["trending"],
            )
        for p in popular:
            if p.id in hybrid:
                hybrid[p.id].score = (hybrid[p.id].score + p.score) / 2
                hybrid[p.id].reasons.append("popular")
            else:
                hybrid[p.id] = RecommendationItem(
                    id=p.id, type=p.type, score=p.score, reasons=["popular"],
                )

        sorted_hybrid = sorted(hybrid.values(), key=lambda x: x.score, reverse=True)
        return sorted_hybrid[:limit]

    def get_category_recommendations(self, category: str, limit: int = 10) -> List[RecommendationItem]:
        items: List[RecommendationItem] = []
        for ds_name, records in self._datasets.items():
            for record in records:
                if record.get("category", "").lower() == category.lower():
                    score = self._score_item(record)
                    items.append(RecommendationItem(
                        id=str(record.get("id", "")),
                        type=record.get("type", ds_name.rstrip("s")),
                        score=round(score, 4),
                        reasons=[f"top_in_{category}"],
                    ))
        items.sort(key=lambda x: x.score, reverse=True)
        return items[:limit]

    def _score_item(self, item: dict) -> float:
        score = 1.0
        hp = item.get("hp")
        score += min(hp / 1000, 1.0) if hp else 0
        rarity_map = {"common": 0.1, "uncommon": 0.3, "rare": 0.5, "epic": 0.7, "legendary": 1.0}
        score += rarity_map.get(item.get("rarity", "common"), 0.1)
        year = item.get("year")
        if year:
            score += min(year / 2025, 1.0) * 0.5
        speed = item.get("top_speed_kmh")
        score += min(speed / 500, 0.5) if speed else 0
        return score

    def _build_reasons(self, target: dict, candidate: dict) -> List[str]:
        reasons: List[str] = []
        if target.get("category") == candidate.get("category"):
            reasons.append("same_category")
        hp_a, hp_b = target.get("hp"), candidate.get("hp")
        if hp_a and hp_b and abs(hp_a - hp_b) / max(hp_a, hp_b) < 0.15:
            reasons.append("similar_hp")
        if target.get("country") == candidate.get("country"):
            reasons.append("same_country")
        ya, yb = target.get("year"), candidate.get("year")
        if ya and yb and abs(ya - yb) <= 5:
            reasons.append("same_era")
        if target.get("vehicle_type") == candidate.get("vehicle_type"):
            reasons.append("same_type")
        return reasons
