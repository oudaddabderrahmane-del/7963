import logging
import time
from typing import Any

logger = logging.getLogger(__name__)


class TrendingGenerator:
    def generate(self, datasets: dict[str, Any]) -> list[dict]:
        logger.info("Computing trending scores...")
        all_items: list[dict] = []
        for ds_name, records in datasets.items():
            if not isinstance(records, list):
                continue
            for rec in records:
                if not isinstance(rec, dict):
                    continue
                all_items.append(rec)

        window_start, window_end = self._get_trending_window()
        scored: list[dict] = []
        for item in all_items:
            velocity = self._compute_velocity(item)
            base_pop = self._compute_base_popularity(item)
            score = self._compute_trending_score(velocity, base_pop)
            scored.append({
                "id": item.get("id", ""),
                "type": item.get("type", item.get("vehicle_type", "unknown")),
                "score": round(score, 4),
                "velocity": round(velocity, 4),
                "growth_rate": round(velocity * 100, 2),
                "window_start": window_start,
                "window_end": window_end,
                "name": item.get("name", ""),
            })

        scored.sort(key=lambda x: x["score"], reverse=True)
        logger.info("Trending computed for %d items", len(scored))
        return scored

    def _compute_velocity(self, item: dict) -> float:
        year = item.get("year")
        year_factor = 0.0
        current_year = 2026
        if year is not None:
            try:
                age = current_year - int(year)
                year_factor = max(0, 1.0 - age / 50.0) * 2.0
            except (ValueError, TypeError):
                year_factor = 0.0

        rarity = item.get("rarity", "common")
        rarity_mult = {
            "common": 0.3,
            "uncommon": 0.5,
            "rare": 0.7,
            "epic": 0.9,
            "legendary": 1.5,
        }.get(rarity.lower(), 0.3)

        hp = item.get("hp")
        hp_factor = 0.0
        if hp is not None:
            try:
                hp_factor = min(1.0, float(hp) / 1500.0)
            except (ValueError, TypeError):
                hp_factor = 0.0

        top_speed = item.get("top_speed_kmh")
        speed_factor = 0.0
        if top_speed is not None:
            try:
                speed_factor = min(1.0, float(top_speed) / 500.0)
            except (ValueError, TypeError):
                speed_factor = 0.0

        velocity = (year_factor * 0.4 + hp_factor * 0.3 + speed_factor * 0.3) * rarity_mult
        return velocity

    def _compute_base_popularity(self, item: dict) -> float:
        hp = item.get("hp")
        hp_val = 0.0
        if hp is not None:
            try:
                hp_val = min(1.0, float(hp) / 2000.0)
            except (ValueError, TypeError):
                hp_val = 0.0

        top_speed = item.get("top_speed_kmh")
        speed_val = 0.0
        if top_speed is not None:
            try:
                speed_val = min(1.0, float(top_speed) / 500.0)
            except (ValueError, TypeError):
                speed_val = 0.0

        rarity = item.get("rarity", "common")
        rarity_val = {
            "common": 0.2,
            "uncommon": 0.4,
            "rare": 0.6,
            "epic": 0.8,
            "legendary": 1.0,
        }.get(rarity.lower(), 0.2)

        category = item.get("category", "")
        cat_val = 0.5
        hot_categories = {"supercar": 1.0, "hypercar": 1.0, "sports car": 0.9, "exotic": 0.8}
        cat_val = hot_categories.get(category.lower(), 0.5)

        return (hp_val * 0.3 + speed_val * 0.3 + rarity_val * 0.25 + cat_val * 0.15)

    def _compute_trending_score(self, velocity: float, base_popularity: float) -> float:
        return velocity * 0.6 + base_popularity * 0.4

    def get_trending(self, datasets: dict[str, Any], limit: int) -> list[dict]:
        scored = self.generate(datasets)
        return scored[:limit]

    def _get_trending_window(self) -> tuple[str, str]:
        now = time.time()
        window_end = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now))
        window_start = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now - 86400))
        return window_start, window_end
