import uuid
from typing import Any, Dict, List, Optional

from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.models.vehicle import LapTime, Track, Vehicle


class RankingService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_vehicle_rankings(
        self, vehicle_type: Optional[str] = None,
        category: Optional[str] = None, metric: str = "horsepower", limit: int = 50,
    ) -> List[dict]:
        metric_map = {
            "horsepower": Vehicle.horsepower,
            "torque": Vehicle.torque,
            "top_speed": Vehicle.top_speed,
            "acceleration": Vehicle.acceleration_0_100,
            "displacement": Vehicle.displacement_cc,
            "weight": Vehicle.weight_kg,
        }
        order_col = metric_map.get(metric, Vehicle.horsepower)
        stmt = (
            select(Vehicle)
            .options(joinedload(Vehicle.manufacturer))
        )
        if vehicle_type:
            stmt = stmt.where(Vehicle.type == vehicle_type)
        if category:
            stmt = stmt.where(Vehicle.category == category)
        stmt = stmt.order_by(desc(order_col)).limit(limit)
        result = await self.db.execute(stmt)
        vehicles = result.unique().scalars().all()
        return [
            {
                "rank": i + 1,
                "id": str(v.id), "name": v.name, "slug": v.slug,
                "year": v.year, "type": v.type, "category": v.category,
                metric: getattr(v, metric_map.get(metric, "horsepower").key if metric != "acceleration" else "acceleration_0_100", None),
                "horsepower": v.horsepower, "top_speed": v.top_speed,
                "image_url": v.image_url,
                "manufacturer": v.manufacturer.name if v.manufacturer else None,
            }
            for i, v in enumerate(vehicles)
        ]

    async def get_track_rankings(
        self, track_id: uuid.UUID, vehicle_type: Optional[str] = None,
        limit: int = 50, offset: int = 0,
    ) -> List[dict]:
        stmt = (
            select(LapTime)
            .where(LapTime.track_id == track_id)
            .order_by(LapTime.time_seconds.asc())
            .offset(offset).limit(limit)
        )
        if vehicle_type:
            stmt = stmt.join(Vehicle).where(Vehicle.type == vehicle_type)
        result = await self.db.execute(stmt)
        laps = result.scalars().all()
        return [
            {
                "rank": i + 1 + offset,
                "id": str(l.id), "vehicle_id": str(l.vehicle_id),
                "user_id": str(l.user_id), "time_seconds": l.time_seconds,
                "conditions": l.conditions, "is_verified": l.is_verified,
                "date": l.date.isoformat() if l.date else None,
            }
            for i, l in enumerate(laps)
        ]

    async def get_user_rankings(self, user_id: uuid.UUID) -> Dict[str, Any]:
        return {"user_id": str(user_id), "rankings": []}

    async def get_global_rankings(self, user_id: uuid.UUID, limit: int = 100) -> List[dict]:
        stmt = (
            select(LapTime)
            .order_by(LapTime.time_seconds.asc())
            .limit(limit)
        )
        result = await self.db.execute(stmt)
        laps = result.scalars().all()
        return [
            {
                "rank": i + 1,
                "id": str(l.id), "vehicle_id": str(l.vehicle_id),
                "user_id": str(l.user_id), "track_id": str(l.track_id),
                "time_seconds": l.time_seconds, "is_verified": l.is_verified,
            }
            for i, l in enumerate(laps)
        ]

    async def update_ranking(
        self, vehicle_id: uuid.UUID, track_id: uuid.UUID,
        time_seconds: float, user_id: uuid.UUID,
    ) -> LapTime:
        lap = LapTime(
            vehicle_id=vehicle_id, track_id=track_id,
            user_id=user_id, time_seconds=time_seconds,
        )
        self.db.add(lap)
        await self.db.commit()
        await self.db.refresh(lap)
        return lap

    async def get_rankings_by_country(self, country: str, limit: int = 50) -> List[dict]:
        return await self.get_global_rankings(uuid.uuid4(), limit)

    async def get_manufacturer_rankings(self, manufacturer_id: uuid.UUID) -> Dict[str, Any]:
        result = await self.db.execute(
            select(func.avg(Vehicle.horsepower)).where(
                Vehicle.manufacturer_id == manufacturer_id
            )
        )
        avg_hp = result.scalar()
        result = await self.db.execute(
            select(func.count()).select_from(Vehicle).where(
                Vehicle.manufacturer_id == manufacturer_id
            )
        )
        count = result.scalar()
        return {
            "manufacturer_id": str(manufacturer_id),
            "total_vehicles": count,
            "avg_horsepower": round(avg_hp, 1) if avg_hp else None,
        }
