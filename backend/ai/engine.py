"""AI Engine: Recommendations, semantic search, telemetry analysis, driver scoring"""
import numpy as np
from typing import Any, Optional
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class AIEngine:
    """Core AI engine for the 7963 platform"""

    def __init__(self, embedding_dim: int = 1536):
        self.embedding_dim = embedding_dim

    async def generate_embedding(self, text: str) -> list[float]:
        """Generate embedding vector for text (placeholder - connect to actual embedding model)"""
        rng = np.random.default_rng(hash(text) & 0xFFFFFFFF)
        vec = rng.random(self.embedding_dim).astype(np.float32)
        vec = vec / np.linalg.norm(vec)
        return vec.tolist()

    async def compute_similarity(self, vec_a: list[float], vec_b: list[float]) -> float:
        a, b = np.array(vec_a), np.array(vec_b)
        return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))

    async def rank_feed(
        self,
        user_id: int,
        items: list[dict],
        user_embedding: Optional[list[float]] = None,
        weights: Optional[dict] = None,
    ) -> list[tuple[dict, float]]:
        """Rank feed items by relevance to user"""
        if weights is None:
            weights = {"recency": 0.3, "popularity": 0.25, "relevance": 0.35, "diversity": 0.1}

        scored = []
        now = datetime.utcnow()

        for item in items:
            recency = 1.0
            if "timestamp" in item:
                age_hours = (now - item["timestamp"]).total_seconds() / 3600
                recency = max(0.01, 1.0 / (1.0 + age_hours * 0.1))

            popularity = item.get("popularity", item.get("likes", 0))
            pop_score = min(1.0, popularity / 10000) if popularity else 0.1

            relevance = 0.5
            if user_embedding and "embedding" in item:
                relevance = await self.compute_similarity(user_embedding, item["embedding"])

            total = (
                weights["recency"] * recency
                + weights["popularity"] * pop_score
                + weights["relevance"] * relevance
            )
            scored.append((item, total))

        scored.sort(key=lambda x: x[1], reverse=True)
        return scored

    async def analyze_telemetry(
        self,
        telemetry_points: list[dict],
    ) -> dict:
        """Analyze telemetry data for insights"""
        if not telemetry_points:
            return {}

        speeds = [p.get("speed", 0) or 0 for p in telemetry_points]
        rpms = [p.get("rpm", 0) or 0 for p in telemetry_points]
        throttles = [p.get("throttle", 0) or 0 for p in telemetry_points]
        brakes = [p.get("brake", 0) or 0 for p in telemetry_points]
        lateral_gs = [p.get("lateral_g", 0) or 0 for p in telemetry_points]

        analysis = {
            "avg_speed": float(np.mean(speeds)) if speeds else 0,
            "max_speed": float(np.max(speeds)) if speeds else 0,
            "min_speed": float(np.min(speeds)) if speeds else 0,
            "speed_variance": float(np.var(speeds)) if len(speeds) > 1 else 0,
            "avg_rpm": float(np.mean(rpms)) if rpms else 0,
            "max_rpm": float(np.max(rpms)) if rpms else 0,
            "avg_throttle": float(np.mean(throttles)) if throttles else 0,
            "avg_brake": float(np.mean(brakes)) if brakes else 0,
            "max_lateral_g": float(np.max([abs(g) for g in lateral_gs])) if lateral_gs else 0,
            "throttle_consistency": float(np.std(throttles)) if len(throttles) > 1 else 0,
            "brake_frequency": sum(1 for b in brakes if b and b > 0) / len(brakes) if brakes else 0,
            "corner_count": sum(1 for g in lateral_gs if g and abs(g) > 0.5),
            "smoothness_score": self._compute_smoothness(speeds, throttles, brakes),
            "optimal_shift_point": self._detect_optimal_shift(rpms),
        }

        return analysis

    async def compute_driver_score(
        self,
        telemetry: list[dict],
        race_results: Optional[list[dict]] = None,
    ) -> dict:
        """Compute comprehensive driver performance score"""
        analysis = await self.analyze_telemetry(telemetry)

        consistency = max(0, min(100, 100 - analysis["speed_variance"] / 10))
        speed_score = min(100, analysis["avg_speed"] / 3) if analysis.get("avg_speed") else 50
        smoothness = max(0, min(100, (1 - min(analysis["smoothness_score"], 1)) * 100))
        precision = max(0, min(100, 100 - analysis["avg_brake"] * 0.5))

        components = {
            "consistency": round(consistency, 1),
            "speed": round(speed_score, 1),
            "smoothness": round(smoothness, 1),
            "precision": round(precision, 1),
        }

        overall = round(sum(components.values()) / len(components), 1)

        recommendations = []
        if consistency < 70:
            recommendations.append("Focus on maintaining consistent lap times across stints")
        if speed_score < 70:
            recommendations.append("Work on corner entry speed - carrying more speed through corners")
        if smoothness < 70:
            recommendations.append("Smoother inputs will reduce tire wear and improve lap times")
        if precision < 70:
            recommendations.append("Brake earlier and more progressively for better rotation")

        return {
            "overall_score": overall,
            "components": components,
            "analysis": analysis,
            "recommendations": recommendations,
        }

    def _compute_smoothness(
        self, speeds: list[float], throttles: list[float], brakes: list[float]
    ) -> float:
        if len(speeds) < 3:
            return 0.0
        speed_changes = np.abs(np.diff(speeds))
        input_changes = np.abs(np.diff(throttles)) + np.abs(np.diff(brakes))
        if len(speed_changes) == 0 or len(input_changes) == 0:
            return 0.0
        return float(np.mean(speed_changes) / (np.mean(input_changes) + 0.001))

    def _detect_optimal_shift(self, rpms: list[float]) -> Optional[int]:
        if len(rpms) < 5:
            return None
        peaks = []
        for i in range(2, len(rpms) - 2):
            if rpms[i] > rpms[i - 1] and rpms[i] > rpms[i - 2] and rpms[i] > rpms[i + 1] and rpms[i] > rpms[i + 2]:
                peaks.append(rpms[i])
        return int(np.mean(peaks)) if peaks else None

    async def recommend_products(
        self,
        user_profile: dict,
        products: list[dict],
        top_k: int = 10,
    ) -> list[dict]:
        """Recommend products based on user profile and preferences"""
        user_vec = await self.generate_embedding(
            f"{user_profile.get('interests', '')} {user_profile.get('sport', '')}"
        )

        scored = []
        for product in products:
            prod_vec = product.get("embedding")
            if not prod_vec:
                prod_vec = await self.generate_embedding(
                    f"{product.get('name', '')} {product.get('description', '')}"
                )
                product["embedding"] = prod_vec

            similarity = await self.compute_similarity(user_vec, prod_vec)
            scored.append((product, similarity))

        scored.sort(key=lambda x: x[1], reverse=True)
        return [item for item, score in scored[:top_k]]


engine = AIEngine()
