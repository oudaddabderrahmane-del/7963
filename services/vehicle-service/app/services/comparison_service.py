import uuid
from typing import Any, Dict, List

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.models.vehicle import LapTime, Track, Vehicle


class ComparisonService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def compare_vehicles(self, vehicle_ids: List[uuid.UUID]) -> List[dict]:
        result = await self.db.execute(
            select(Vehicle)
            .options(joinedload(Vehicle.manufacturer))
            .where(Vehicle.id.in_(vehicle_ids))
        )
        vehicles = result.unique().scalars().all()
        return [
            {
                "id": str(v.id), "name": v.name, "year": v.year,
                "type": v.type, "category": v.category,
                "engine_type": v.engine_type, "displacement_cc": v.displacement_cc,
                "horsepower": v.horsepower, "torque": v.torque,
                "weight_kg": v.weight_kg, "top_speed": v.top_speed,
                "acceleration_0_100": v.acceleration_0_100,
                "price_range_min": v.price_range_min,
                "price_range_max": v.price_range_max,
                "image_url": v.image_url,
                "manufacturer": v.manufacturer.name if v.manufacturer else None,
                "specs": v.specs,
            }
            for v in vehicles
        ]

    async def compare_on_track(self, vehicle_ids: List[uuid.UUID], track_id: uuid.UUID) -> List[dict]:
        result = await self.db.execute(
            select(LapTime)
            .where(
                LapTime.vehicle_id.in_(vehicle_ids),
                LapTime.track_id == track_id,
                LapTime.is_verified == True,
            )
            .order_by(LapTime.time_seconds.asc())
        )
        laps = result.scalars().all()
        return [
            {
                "vehicle_id": str(l.vehicle_id),
                "time_seconds": l.time_seconds,
                "conditions": l.conditions,
                "date": l.date.isoformat() if l.date else None,
            }
            for l in laps
        ]

    async def get_comparison_share_data(self, comparison_id: str) -> Dict[str, Any]:
        return {
            "comparison_id": comparison_id,
            "share_url": f"/compare/{comparison_id}",
            "vehicles": [],
        }

    async def compare_by_category(self, category: str, limit: int = 10) -> List[dict]:
        result = await self.db.execute(
            select(Vehicle)
            .options(joinedload(Vehicle.manufacturer))
            .where(Vehicle.category == category)
            .order_by(Vehicle.horsepower.desc())
            .limit(limit)
        )
        vehicles = result.unique().scalars().all()
        return [
            {
                "id": str(v.id), "name": v.name, "year": v.year,
                "horsepower": v.horsepower, "torque": v.torque,
                "top_speed": v.top_speed, "weight_kg": v.weight_kg,
                "manufacturer": v.manufacturer.name if v.manufacturer else None,
                "image_url": v.image_url,
            }
            for v in vehicles
        ]

    async def find_similar_vehicles(self, vehicle_id: uuid.UUID, limit: int = 6) -> List[dict]:
        result = await self.db.execute(select(Vehicle).where(Vehicle.id == vehicle_id))
        vehicle = result.scalar_one_or_none()
        if not vehicle:
            return []
        similar = await self.db.execute(
            select(Vehicle)
            .options(joinedload(Vehicle.manufacturer))
            .where(
                Vehicle.type == vehicle.type,
                Vehicle.category == vehicle.category,
                Vehicle.id != vehicle_id,
            )
            .order_by(Vehicle.horsepower.desc())
            .limit(limit)
        )
        vehicles = similar.unique().scalars().all()
        return [
            {
                "id": str(v.id), "name": v.name, "year": v.year,
                "horsepower": v.horsepower, "image_url": v.image_url,
                "manufacturer": v.manufacturer.name if v.manufacturer else None,
            }
            for v in vehicles
        ]
