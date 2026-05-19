import logging
import numpy as np
from typing import Any, Optional
from uuid import UUID

from app.models.rider import RiderProfile, RiderStat
from app.models.telemetry import Telemetry

logger = logging.getLogger("7963.scoring_service")


class ScoringService:
    def __init__(self):
        self._weights = {
            "consistency": 0.25,
            "speed": 0.25,
            "smoothness": 0.20,
            "precision": 0.20,
            "experience": 0.10,
        }

    async def compute_rider_score(self, rider: RiderProfile, telemetry_data: list[dict[str, Any]] | None = None) -> dict[str, float]:
        if telemetry_data:
            scores = self._analyze_telemetry_scores(telemetry_data)
        else:
            scores = {
                "consistency_score": rider.consistency_score or 50.0,
                "speed_score": rider.speed_score or 50.0,
                "smoothness_score": rider.smoothness_score or 50.0,
                "precision_score": rider.precision_score or 50.0,
            }

        experience_factor = min(rider.total_races / 100, 1.0) * 100

        overall = (
            scores["consistency_score"] * self._weights["consistency"]
            + scores["speed_score"] * self._weights["speed"]
            + scores["smoothness_score"] * self._weights["smoothness"]
            + scores["precision_score"] * self._weights["precision"]
            + experience_factor * self._weights["experience"]
        )

        return {
            "overall": round(max(0, min(100, overall)), 1),
            "consistency_score": round(scores["consistency_score"], 1),
            "speed_score": round(scores["speed_score"], 1),
            "smoothness_score": round(scores["smoothness_score"], 1),
            "precision_score": round(scores["precision_score"], 1),
            "experience_factor": round(experience_factor, 1),
        }

    def _analyze_telemetry_scores(self, telemetry: list[dict[str, Any]]) -> dict[str, float]:
        if not telemetry:
            return {"consistency_score": 50.0, "speed_score": 50.0, "smoothness_score": 50.0, "precision_score": 50.0}

        speeds = np.array([t.get("speed", 0) for t in telemetry if t.get("speed") is not None])
        rpms = np.array([t.get("rpm", 0) for t in telemetry if t.get("rpm") is not None])
        throttles = np.array([t.get("throttle", 0) for t in telemetry if t.get("throttle") is not None])
        brakes = np.array([t.get("brake", 0) for t in telemetry if t.get("brake") is not None])
        lateral_gs = np.array([abs(t.get("lateral_g", 0)) for t in telemetry if t.get("lateral_g") is not None])

        consistency_score = self._compute_consistency(speeds, throttles, brakes) if len(speeds) > 1 else 50.0
        speed_score = self._compute_speed(speeds) if len(speeds) > 0 else 50.0
        smoothness_score = self._compute_smoothness(throttles, brakes, lateral_gs) if len(throttles) > 0 else 50.0
        precision_score = self._compute_precision(throttles, brakes, lateral_gs) if len(lateral_gs) > 0 else 50.0

        return {
            "consistency_score": consistency_score,
            "speed_score": speed_score,
            "smoothness_score": smoothness_score,
            "precision_score": precision_score,
        }

    def _compute_consistency(self, speeds: np.ndarray, throttles: np.ndarray, brakes: np.ndarray) -> float:
        speed_std = np.std(speeds) if np.std(speeds) > 0 else 1
        throttle_std = np.std(throttles) if np.std(throttles) > 0 else 1
        brake_std = np.std(brakes) if np.std(brakes) > 0 else 1

        consistency = 100 - min(
            (speed_std / np.mean(speeds) * 100) if np.mean(speeds) > 0 else 0,
            100
        ) * 0.4
        consistency -= min(throttle_std * 2, 30) * 0.3
        consistency -= min(brake_std * 2, 30) * 0.3
        return max(0, min(100, consistency))

    def _compute_speed(self, speeds: np.ndarray) -> float:
        avg_speed = np.mean(speeds)
        max_speed = np.max(speeds)
        speed_consistency = 100 - min(np.std(speeds) / avg_speed * 100, 100) * 0.3 if avg_speed > 0 else 0
        peak_factor = min(max_speed / 300, 1.0) * 30
        return max(0, min(100, speed_consistency * 0.7 + peak_factor))

    def _compute_smoothness(self, throttles: np.ndarray, brakes: np.ndarray, lateral_gs: np.ndarray) -> float:
        throttle_changes = np.abs(np.diff(throttles))
        brake_changes = np.abs(np.diff(brakes))
        total_jerk = np.mean(throttle_changes) * 0.4 + np.mean(brake_changes) * 0.4
        if len(lateral_gs) > 1:
            lateral_jerk = np.mean(np.abs(np.diff(lateral_gs))) * 0.2
            total_jerk += lateral_jerk
        smoothness = 100 - min(total_jerk * 5, 100)
        return max(0, min(100, smoothness))

    def _compute_precision(self, throttles: np.ndarray, brakes: np.ndarray, lateral_gs: np.ndarray) -> float:
        apex_consistency = 100 - min(np.std(lateral_gs) * 10, 100) if len(lateral_gs) > 1 else 50
        brake_precision = 100 - min(np.std(brakes) * 10, 100) if len(brakes) > 1 else 50
        throttle_precision = 100 - min(np.std(throttles) * 8, 100) if len(throttles) > 1 else 50
        return max(0, min(100, apex_consistency * 0.4 + brake_precision * 0.35 + throttle_precision * 0.25))


scoring_service = ScoringService()
