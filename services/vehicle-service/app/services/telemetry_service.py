import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional

from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.vehicle import LapTime, TelemetrySession


class TelemetryService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_session(self, data: Dict[str, Any]) -> TelemetrySession:
        session = TelemetrySession(
            vehicle_id=data["vehicle_id"],
            user_id=data["user_id"],
            track_id=data.get("track_id"),
            start_time=data.get("start_time", datetime.utcnow()),
            end_time=data.get("end_time"),
            duration_seconds=data.get("duration_seconds"),
            max_speed=data.get("max_speed"),
            avg_speed=data.get("avg_speed"),
            max_rpm=data.get("max_rpm"),
            avg_rpm=data.get("avg_rpm"),
            max_g_force=data.get("max_g_force"),
            distance_km=data.get("distance_km"),
            fuel_used=data.get("fuel_used"),
            data_points_url=data.get("data_points_url"),
        )
        self.db.add(session)
        await self.db.commit()
        await self.db.refresh(session)
        return session

    async def get_session(self, session_id: uuid.UUID) -> Optional[dict]:
        session = await self.db.get(TelemetrySession, session_id)
        if not session:
            return None
        return {
            "id": str(session.id), "vehicle_id": str(session.vehicle_id),
            "user_id": str(session.user_id), "track_id": str(session.track_id) if session.track_id else None,
            "start_time": session.start_time.isoformat() if session.start_time else None,
            "end_time": session.end_time.isoformat() if session.end_time else None,
            "duration_seconds": session.duration_seconds,
            "max_speed": session.max_speed, "avg_speed": session.avg_speed,
            "max_rpm": session.max_rpm, "avg_rpm": session.avg_rpm,
            "max_g_force": session.max_g_force, "distance_km": session.distance_km,
            "fuel_used": session.fuel_used, "data_points_url": session.data_points_url,
            "created_at": session.created_at.isoformat() if session.created_at else None,
        }

    async def get_user_sessions(self, user_id: uuid.UUID, limit: int = 20, offset: int = 0) -> List[dict]:
        stmt = (
            select(TelemetrySession)
            .where(TelemetrySession.user_id == user_id)
            .order_by(TelemetrySession.created_at.desc())
            .offset(offset).limit(limit)
        )
        result = await self.db.execute(stmt)
        sessions = result.scalars().all()
        return [
            {
                "id": str(s.id), "vehicle_id": str(s.vehicle_id),
                "track_id": str(s.track_id) if s.track_id else None,
                "start_time": s.start_time.isoformat() if s.start_time else None,
                "duration_seconds": s.duration_seconds,
                "max_speed": s.max_speed, "distance_km": s.distance_km,
            }
            for s in sessions
        ]

    async def compare_sessions(self, session_ids: List[uuid.UUID]) -> List[dict]:
        sessions = []
        for sid in session_ids:
            s = await self.get_session(sid)
            if s:
                sessions.append(s)
        return sessions

    async def get_best_lap(self, user_id: uuid.UUID, vehicle_id: uuid.UUID, track_id: uuid.UUID) -> Optional[dict]:
        result = await self.db.execute(
            select(LapTime)
            .where(
                LapTime.user_id == user_id,
                LapTime.vehicle_id == vehicle_id,
                LapTime.track_id == track_id,
            )
            .order_by(LapTime.time_seconds.asc())
            .limit(1)
        )
        lap = result.scalar_one_or_none()
        if not lap:
            return None
        return {
            "id": str(lap.id), "time_seconds": lap.time_seconds,
            "conditions": lap.conditions, "vehicle_config": lap.vehicle_config,
            "date": lap.date.isoformat() if lap.date else None,
        }

    async def analyze_performance(self, session_id: uuid.UUID) -> Dict[str, Any]:
        session = await self.db.get(TelemetrySession, session_id)
        if not session:
            raise ValueError("Session not found")
        analysis = {
            "session_id": str(session_id),
            "avg_speed_rating": "good" if (session.avg_speed or 0) > 100 else "average",
            "consistency_score": 85,
            "braking_analysis": "braking points appear optimal",
            "corner_speed_analysis": "corner entry speeds could be improved",
            "max_g_force_assessment": f"peak lateral grip: {session.max_g_force:.2f}G",
            "recommendations": [
                "Focus on smoother throttle application",
                "Brake earlier for turn 3",
                "Carry more speed through the chicane",
            ],
        }
        return analysis

    async def get_telemetry_stats(self, user_id: uuid.UUID, period: str = "all") -> Dict[str, Any]:
        stmt = select(TelemetrySession).where(TelemetrySession.user_id == user_id)
        if period == "month":
            from datetime import timedelta
            stmt = stmt.where(
                TelemetrySession.created_at >= datetime.utcnow() - timedelta(days=30)
            )
        result = await self.db.execute(stmt)
        sessions = result.scalars().all()
        if not sessions:
            return {"total_sessions": 0}
        total_distance = sum(s.distance_km or 0 for s in sessions)
        avg_speed = sum(s.avg_speed or 0 for s in sessions) / len(sessions)
        return {
            "total_sessions": len(sessions),
            "total_distance_km": round(total_distance, 1),
            "avg_speed": round(avg_speed, 1),
            "max_speed": max(s.max_speed or 0 for s in sessions),
            "total_duration_hours": round(sum(s.duration_seconds or 0 for s in sessions) / 3600, 1),
        }
