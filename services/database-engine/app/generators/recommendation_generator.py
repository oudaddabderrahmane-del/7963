import logging
import math
from collections import defaultdict
from typing import Any

logger = logging.getLogger(__name__)


class RecommendationGenerator:
    def generate(self, datasets: dict[str, Any]) -> dict[str, Any]:
        logger.info("Pre-computing recommendations...")
        vehicles = datasets.get("vehicles", [])
        if not isinstance(vehicles, list):
            vehicles = []
        tracks = datasets.get("tracks", [])
        if not isinstance(tracks, list):
            tracks = []
        games = datasets.get("games", [])
        if not isinstance(games, list):
            games = []

        feature_vectors: dict[str, list[float]] = {}
        for v in vehicles:
            if not isinstance(v, dict):
                continue
            vid = v.get("id", "")
            if vid:
                feature_vectors[vid] = self._extract_features(v, vehicles)

        logger.info("Built %d feature vectors", len(feature_vectors))
        similar_matrix = self._compute_similarity_matrix(vehicles, feature_vectors)

        category_recs = self._build_category_recommendations(datasets)
        cross_type_recs = self._build_cross_type_recommendations(datasets)

        recommendations: dict[str, Any] = {
            "similar_vehicles": similar_matrix,
            "category_recommendations": category_recs,
            "cross_type_recommendations": cross_type_recs,
            "total_items": len(feature_vectors),
        }
        logger.info("Recommendations computed for %d items", len(feature_vectors))
        return recommendations

    def _compute_similarity_matrix(
        self,
        dataset: list[dict],
        feature_vectors: dict[str, list[float]],
    ) -> dict[str, list[dict]]:
        matrix: dict[str, list[dict]] = {}
        item_ids = list(feature_vectors.keys())
        for i, vid in enumerate(item_ids):
            vec_a = feature_vectors[vid]
            similarities: list[tuple[str, float]] = []
            for j, other_id in enumerate(item_ids):
                if vid == other_id:
                    continue
                vec_b = feature_vectors[other_id]
                sim = self._cosine_similarity(vec_a, vec_b)
                if not math.isnan(sim):
                    similarities.append((other_id, sim))
            similarities.sort(key=lambda x: x[1], reverse=True)
            matrix[vid] = [
                {"id": sid, "score": round(score, 4)}
                for sid, score in similarities[:50]
            ]
        return matrix

    def _extract_features(self, item: dict, all_items: list[dict]) -> list[float]:
        hp = item.get("hp", 0) or 0
        torque = item.get("torque_nm", 0) or 0
        weight = item.get("weight_kg", 0) or 0
        top_speed = item.get("top_speed_kmh", 0) or 0
        year = item.get("year", 2000) or 2000

        hp_norm = self._normalize(float(hp), 0, 2000)
        torque_norm = self._normalize(float(torque), 0, 2000)
        weight_norm = self._normalize(float(weight), 500, 3000, invert=True)
        speed_norm = self._normalize(float(top_speed), 0, 500)
        year_norm = self._normalize(float(year), 1900, 2026)

        all_categories = sorted(set(
            str(v.get("category", "")) for v in all_items if isinstance(v, dict)
        ))
        all_types = sorted(set(
            str(v.get("type", v.get("vehicle_type", ""))) for v in all_items if isinstance(v, dict)
        ))
        all_countries = sorted(set(
            str(v.get("country", "")) for v in all_items if isinstance(v, dict)
        ))
        all_drivetrains = sorted(set(
            str(v.get("drivetrain", "")) for v in all_items if isinstance(v, dict)
        ))

        cat_encoded = self._encode_categorical(str(item.get("category", "")), all_categories)
        type_encoded = self._encode_categorical(str(item.get("type", item.get("vehicle_type", ""))), all_types)
        country_encoded = self._encode_categorical(str(item.get("country", "")), all_countries)
        drivetrain_encoded = self._encode_categorical(str(item.get("drivetrain", "")), all_drivetrains)

        features = [
            hp_norm, torque_norm, weight_norm,
            speed_norm, year_norm,
        ]
        features.extend(cat_encoded)
        features.extend(type_encoded)
        features.extend(country_encoded[:5])
        features.extend(drivetrain_encoded[:3])
        return features

    def _encode_categorical(self, value: str, all_values: list[str]) -> list[float]:
        vec = [0.0] * len(all_values)
        if value in all_values:
            idx = all_values.index(value)
            vec[idx] = 1.0
        return vec

    def _normalize(self, value: float, min_v: float, max_v: float, invert: bool = False) -> float:
        if max_v <= min_v:
            return 0.5
        norm = (value - min_v) / (max_v - min_v)
        norm = max(0.0, min(1.0, norm))
        if invert:
            norm = 1.0 - norm
        return norm

    def _cosine_similarity(self, a: list[float], b: list[float]) -> float:
        if len(a) != len(b):
            return 0.0
        dot = sum(ai * bi for ai, bi in zip(a, b))
        mag_a = math.sqrt(sum(ai * ai for ai in a))
        mag_b = math.sqrt(sum(bi * bi for bi in b))
        if mag_a == 0 or mag_b == 0:
            return 0.0
        return dot / (mag_a * mag_b)

    def get_recommendations_for_item(
        self,
        item_id: str,
        all_items: list[dict],
        limit: int = 10,
    ) -> list[dict]:
        feature_vectors: dict[str, list[float]] = {}
        for v in all_items:
            if not isinstance(v, dict):
                continue
            vid = v.get("id", "")
            if vid:
                feature_vectors[vid] = self._extract_features(v, all_items)

        if item_id not in feature_vectors:
            return []

        target_vec = feature_vectors[item_id]
        similarities: list[tuple[str, float]] = []
        for other_id, vec in feature_vectors.items():
            if other_id == item_id:
                continue
            sim = self._cosine_similarity(target_vec, vec)
            if not math.isnan(sim):
                similarities.append((other_id, sim))

        similarities.sort(key=lambda x: x[1], reverse=True)
        result_ids = {sid for sid, _ in similarities[:limit]}
        return [
            v for v in all_items
            if isinstance(v, dict) and v.get("id") in result_ids
        ]

    def _build_category_recommendations(self, datasets: dict[str, Any]) -> dict[str, list[dict]]:
        vehicles = datasets.get("vehicles", [])
        if not isinstance(vehicles, list):
            return {}
        cat_groups: dict[str, list[dict]] = defaultdict(list)
        for v in vehicles:
            if not isinstance(v, dict):
                continue
            cat = v.get("category", "unknown")
            cat_groups[cat].append(v)

        cat_recs: dict[str, list[dict]] = {}
        for cat, group in cat_groups.items():
            group.sort(key=lambda x: float(x.get("hp", 0) or 0), reverse=True)
            cat_recs[cat] = [{"id": v.get("id", ""), "name": v.get("name", ""), "hp": v.get("hp")} for v in group[:10]]
        return cat_recs

    def _build_cross_type_recommendations(self, datasets: dict[str, Any]) -> dict[str, list[dict]]:
        vehicles = datasets.get("vehicles", [])
        if not isinstance(vehicles, list):
            return {}
        type_groups: dict[str, list[dict]] = defaultdict(list)
        for v in vehicles:
            if not isinstance(v, dict):
                continue
            vtype = v.get("type", v.get("vehicle_type", "unknown"))
            type_groups[vtype].append(v)

        cross: dict[str, list[dict]] = {}
        type_keys = list(type_groups.keys())
        for i, t1 in enumerate(type_keys):
            for t2 in type_keys[i + 1:]:
                key = f"{t1}_to_{t2}"
                cross[key] = []
                for v1 in type_groups[t1][:5]:
                    for v2 in type_groups[t2][:5]:
                        cross[key].append({
                            "from": {"id": v1.get("id", ""), "name": v1.get("name", ""), "type": t1},
                            "to": {"id": v2.get("id", ""), "name": v2.get("name", ""), "type": t2},
                            "reason": f"If you like the {v1.get('name', '')}, try the {v2.get('name', '')}",
                        })
        return cross
