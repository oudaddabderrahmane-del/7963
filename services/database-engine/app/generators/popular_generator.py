import logging
from collections import defaultdict
from typing import Any

logger = logging.getLogger(__name__)

_RARITY_MAP = {
    "common": 1,
    "uncommon": 2,
    "rare": 3,
    "epic": 4,
    "legendary": 5,
}


class PopularGenerator:
    def generate(self, datasets: dict[str, Any]) -> list[dict]:
        logger.info("Computing popularity scores...")
        all_items: list[dict] = []
        for ds_name, records in datasets.items():
            if not isinstance(records, list):
                continue
            for rec in records:
                if not isinstance(rec, dict):
                    continue
                all_items.append(rec)

        scored: list[dict] = []
        for item in all_items:
            score = self._compute_popularity_score(item)
            scored.append({
                "id": item.get("id", ""),
                "type": item.get("type", item.get("vehicle_type", "unknown")),
                "score": round(score, 4),
                "view_count": item.get("view_count", 0),
                "like_count": item.get("like_count", 0),
                "share_count": item.get("share_count", 0),
                "period": "all_time",
                "name": item.get("name", ""),
            })

        scored.sort(key=lambda x: x["score"], reverse=True)
        logger.info("Popularity computed for %d items", len(scored))
        return scored

    def _compute_popularity_score(self, item: dict) -> float:
        current_year = 2026
        year = item.get("year")
        year_recency = 0.0
        if year is not None:
            try:
                year_recency = max(0, 1.0 - (current_year - int(year)) / 100.0)
            except (ValueError, TypeError):
                year_recency = 0.0

        hp = item.get("hp", 0)
        hp_val = 0.0
        if hp is not None:
            try:
                hp_val = min(1.0, float(hp) / 2000.0)
            except (ValueError, TypeError):
                hp_val = 0.0

        top_speed = item.get("top_speed_kmh", 0)
        speed_val = 0.0
        if top_speed is not None:
            try:
                speed_val = min(1.0, float(top_speed) / 500.0)
            except (ValueError, TypeError):
                speed_val = 0.0

        rarity = item.get("rarity", "common")
        rarity_val = self._normalize_rarity(rarity) / 5.0

        company = item.get("company", "")
        company_pop = 0.5
        company_popularity_map = {
            "ferrari": 1.0, "porsche": 0.95, "lamborghini": 0.95,
            "bugatti": 0.9, "koenigsegg": 0.9, "mclaren": 0.85,
            "bmw": 0.8, "mercedes-benz": 0.8, "audi": 0.75,
            "toyota": 0.7, "honda": 0.7, "ford": 0.65,
            "chevrolet": 0.6, "nissan": 0.6, "volkswagen": 0.55,
        }
        if company.lower() in company_popularity_map:
            company_pop = company_popularity_map[company.lower()]

        category = item.get("category", "")
        cat_pop = 0.5
        category_popularity_map = {
            "supercar": 1.0, "hypercar": 1.0, "sports car": 0.9,
            "muscle car": 0.8, "exotic": 0.85, "concept": 0.7,
            "sedan": 0.4, "suv": 0.4, "hatchback": 0.3,
            "truck": 0.3, "motorcycle": 0.6,
        }
        if category.lower() in category_popularity_map:
            cat_pop = category_popularity_map[category.lower()]

        score = (
            year_recency * 0.2 +
            hp_val * 0.15 +
            speed_val * 0.15 +
            rarity_val * 0.2 +
            company_pop * 0.2 +
            cat_pop * 0.1
        )
        return score

    def _compute_period_popularity(self, items: list[dict], period: str) -> list[dict]:
        scored: list[dict] = []
        for item in items:
            score = self._compute_popularity_score(item)
            scored.append({
                "id": item.get("id", ""),
                "type": item.get("type", item.get("vehicle_type", "unknown")),
                "score": round(score, 4),
                "period": period,
                "name": item.get("name", ""),
            })
        scored.sort(key=lambda x: x["score"], reverse=True)
        return scored

    def get_top_popular(self, datasets: dict[str, Any], limit: int) -> list[dict]:
        scored = self.generate(datasets)
        return scored[:limit]

    def _normalize_rarity(self, rarity: str) -> int:
        return _RARITY_MAP.get(rarity.lower(), 1)
