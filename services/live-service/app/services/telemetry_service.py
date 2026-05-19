import json
from datetime import datetime, timezone

import numpy as np

from app.models.live import StreamTelemetry


class TelemetryService:
    def __init__(self):
        self._redis = None

    async def _get_redis(self):
        if self._redis is None:
            import redis.asyncio as aioredis
            from app.config import settings
            self._redis = aioredis.from_url(settings.REDIS_URL, decode_responses=True)
        return self._redis

    async def push_telemetry(self, db, stream_id: str, telemetry_data: dict) -> None:
        telemetry = StreamTelemetry(
            stream_id=stream_id,
            rider_id=telemetry_data.get("rider_id"),
            speed=telemetry_data.get("speed"),
            rpm=telemetry_data.get("rpm"),
            throttle=telemetry_data.get("throttle"),
            brake=telemetry_data.get("brake"),
            gear=telemetry_data.get("gear"),
            lateral_g=telemetry_data.get("lateral_g"),
            recorded_at=datetime.fromisoformat(telemetry_data["recorded_at"]) if telemetry_data.get("recorded_at") else datetime.now(timezone.utc),
        )
        telemetry.live_score = self.calculate_live_score({
            "speed": telemetry.speed,
            "rpm": telemetry.rpm,
            "throttle": telemetry.throttle,
            "brake": telemetry.brake,
            "gear": telemetry.gear,
            "lateral_g": telemetry.lateral_g,
        })
        db.add(telemetry)
        try:
            r = await self._get_redis()
            payload = {
                "stream_id": stream_id,
                "speed": telemetry.speed,
                "rpm": telemetry.rpm,
                "live_score": telemetry.live_score,
                "recorded_at": telemetry.recorded_at.isoformat() if telemetry.recorded_at else None,
            }
            await r.publish(f"telemetry:{stream_id}", json.dumps(payload, default=str))
        except Exception:
            pass

    async def get_telemetry(self, db, stream_id: str, since: str | None = None) -> list:
        from sqlalchemy import select
        query = select(StreamTelemetry).where(StreamTelemetry.stream_id == stream_id)
        if since:
            since_dt = datetime.fromisoformat(since)
            query = query.where(StreamTelemetry.recorded_at >= since_dt)
        query = query.order_by(StreamTelemetry.recorded_at.asc()).limit(5000)
        result = await db.execute(query)
        points = result.scalars().all()
        return [self._telemetry_to_dict(t) for t in points]

    async def get_latest_telemetry(self, db, stream_id: str) -> dict | None:
        from sqlalchemy import select, desc
        query = select(StreamTelemetry).where(StreamTelemetry.stream_id == stream_id).order_by(desc(StreamTelemetry.recorded_at)).limit(1)
        result = await db.execute(query)
        t = result.scalar_one_or_none()
        if t:
            return self._telemetry_to_dict(t)
        return None

    async def get_telemetry_summary(self, db, stream_id: str) -> dict:
        from sqlalchemy import text as sa_text
        row = await db.execute(sa_text("""
            SELECT
                COUNT(*) as total_points,
                AVG(speed) as avg_speed,
                MAX(speed) as max_speed,
                AVG(rpm) as avg_rpm,
                MAX(rpm) as max_rpm,
                AVG(throttle) as avg_throttle,
                AVG(brake) as avg_brake,
                AVG(lateral_g) as avg_lateral_g
            FROM stream_telemetry WHERE stream_id = :sid
        """), {"sid": stream_id})
        r = row.fetchone()
        if not r:
            return {}
        return {
            "total_points": r[0],
            "avg_speed": round(float(r[1]), 2) if r[1] else 0,
            "max_speed": round(float(r[2]), 2) if r[2] else 0,
            "avg_rpm": round(float(r[3]), 2) if r[3] else 0,
            "max_rpm": round(float(r[4]), 2) if r[4] else 0,
            "avg_throttle": round(float(r[5]), 2) if r[5] else 0,
            "avg_brake": round(float(r[6]), 2) if r[6] else 0,
            "avg_lateral_g": round(float(r[7]), 4) if r[7] else 0,
        }

    def calculate_live_score(self, telemetry_data: dict) -> float:
        speed = telemetry_data.get("speed", 0) or 0
        rpm = telemetry_data.get("rpm", 0) or 0
        throttle = telemetry_data.get("throttle", 0) or 0
        brake = telemetry_data.get("brake", 0) or 0
        lateral_g = telemetry_data.get("lateral_g", 0) or 0

        speed_score = min(100, speed / 3)
        rpm_control = max(0, 100 - abs(rpm - 6000) / 100)
        throttle_eff = throttle * 100
        brake_eff = max(0, 100 - brake * 200)
        g_score = max(0, 100 - abs(lateral_g) * 50)

        score = (speed_score * 0.25 + rpm_control * 0.2 + throttle_eff * 0.2 + brake_eff * 0.15 + g_score * 0.2)
        return round(min(100, max(0, score)), 2)

    def detect_anomalies(self, telemetry_data: dict) -> list[dict]:
        anomalies = []
        speed = telemetry_data.get("speed", 0) or 0
        rpm = telemetry_data.get("rpm", 0) or 0
        brake = telemetry_data.get("brake", 0) or 0
        lateral_g = telemetry_data.get("lateral_g", 0) or 0

        if speed > 100:
            anomalies.append({"type": "extreme_speed", "value": speed, "severity": "high"})
        if rpm > 12000:
            anomalies.append({"type": "over_rev", "value": rpm, "severity": "high"})
        if brake > 0.9:
            anomalies.append({"type": "hard_braking", "value": brake, "severity": "medium"})
        if abs(lateral_g) > 2.0:
            anomalies.append({"type": "extreme_lateral_g", "value": lateral_g, "severity": "medium"})
        return anomalies

    def _telemetry_to_dict(self, t: StreamTelemetry) -> dict:
        return {
            "id": t.id,
            "stream_id": t.stream_id,
            "rider_id": t.rider_id,
            "speed": t.speed,
            "rpm": t.rpm,
            "throttle": t.throttle,
            "brake": t.brake,
            "gear": t.gear,
            "lateral_g": t.lateral_g,
            "live_score": t.live_score,
            "recorded_at": t.recorded_at.isoformat() if t.recorded_at else None,
        }
