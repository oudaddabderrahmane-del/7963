import logging
from typing import Any, Optional
from uuid import UUID
import numpy as np

from app.core.database import db
from app.models.telemetry import Telemetry
from sqlalchemy import select, func

logger = logging.getLogger("7963.telemetry_service")


class TelemetryService:
    async def analyze_session(self, session_id: str | UUID) -> dict[str, Any]:
        from sqlalchemy import select
        rows = await db.fetch_all(
            select(Telemetry).where(Telemetry.session_id == str(session_id))
        )
        if not rows:
            return {"error": "Session not found"}

        speeds = [r.speed for r in rows if r.speed is not None]
        rpms = [r.rpm for r in rows if r.rpm is not None]
        throttles = [r.throttle for r in rows if r.throttle is not None]
        brakes = [r.brake for r in rows if r.brake is not None]

        if not speeds:
            return {"error": "No telemetry data points"}

        return {
            "session_id": str(session_id),
            "data_points": len(rows),
            "speed": {
                "avg": round(float(np.mean(speeds)), 2),
                "max": round(float(np.max(speeds)), 2),
                "min": round(float(np.min(speeds)), 2),
                "std": round(float(np.std(speeds)), 2),
            },
            "rpm": {
                "avg": round(float(np.mean(rpms)), 2) if rpms else 0,
                "max": round(float(np.max(rpms)), 2) if rpms else 0,
            },
            "throttle": {
                "avg": round(float(np.mean(throttles)), 2) if throttles else 0,
                "max": round(float(np.max(throttles)), 2) if throttles else 0,
            },
            "brake": {
                "avg": round(float(np.mean(brakes)), 2) if brakes else 0,
                "max": round(float(np.max(brakes)), 2) if brakes else 0,
            },
        }

    async def get_rider_stats(self, rider_id: str | UUID) -> dict[str, Any]:
        from app.models.rider import RiderStat, RiderProfile
        from sqlalchemy import select

        stat = await db.fetch_one(
            select(RiderStat).where(RiderStat.rider_id == str(rider_id))
        )
        if not stat:
            return {"rider_id": str(rider_id), "total_sessions": 0, "total_laps": 0}

        return {
            "rider_id": str(rider_id),
            "total_sessions": stat.total_sessions or 0,
            "total_laps": stat.total_laps or 0,
            "total_distance_km": stat.total_distance_km or 0.0,
            "total_time_hours": stat.total_time_hours or 0.0,
            "avg_speed_kmh": stat.avg_speed_kmh or 0.0,
            "max_speed_kmh": stat.max_speed_kmh or 0.0,
            "best_lap_time": stat.best_lap_time,
            "avg_lap_time": stat.avg_lap_time,
        }


telemetry_service = TelemetryService()
