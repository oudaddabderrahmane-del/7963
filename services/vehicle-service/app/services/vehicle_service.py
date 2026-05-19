import uuid
from typing import Any, Dict, List, Optional

from sqlalchemy import and_, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.models.vehicle import Manufacturer, Vehicle


class VehicleService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_vehicle(self, slug: str) -> Optional[dict]:
        result = await self.db.execute(
            select(Vehicle)
            .options(joinedload(Vehicle.manufacturer), joinedload(Vehicle.variants))
            .where(Vehicle.slug == slug)
        )
        vehicle = result.unique().scalar_one_or_none()
        if not vehicle:
            return None
        return {
            "id": str(vehicle.id), "manufacturer_id": str(vehicle.manufacturer_id),
            "name": vehicle.name, "slug": vehicle.slug, "year": vehicle.year,
            "type": vehicle.type, "category": vehicle.category,
            "engine_type": vehicle.engine_type, "displacement_cc": vehicle.displacement_cc,
            "horsepower": vehicle.horsepower, "torque": vehicle.torque,
            "weight_kg": vehicle.weight_kg, "top_speed": vehicle.top_speed,
            "acceleration_0_100": vehicle.acceleration_0_100,
            "price_range_min": vehicle.price_range_min, "price_range_max": vehicle.price_range_max,
            "description": vehicle.description, "image_url": vehicle.image_url,
            "gallery_urls": vehicle.gallery_urls, "specs": vehicle.specs,
            "is_electric": vehicle.is_electric, "is_verified": vehicle.is_verified,
            "manufacturer": {
                "id": str(vehicle.manufacturer.id), "name": vehicle.manufacturer.name,
                "slug": vehicle.manufacturer.slug, "logo_url": vehicle.manufacturer.logo_url,
            } if vehicle.manufacturer else None,
            "variants": [
                {
                    "id": str(v.id), "name": v.name, "year": v.year,
                    "horsepower": v.horsepower, "price": v.price,
                    "is_available": v.is_available,
                }
                for v in (vehicle.variants or [])
            ],
            "created_at": vehicle.created_at.isoformat() if vehicle.created_at else None,
        }

    async def search_vehicles(
        self, query: Optional[str] = None,
        vehicle_type: Optional[str] = None, category: Optional[str] = None,
        manufacturer_id: Optional[uuid.UUID] = None,
        min_year: Optional[int] = None, max_year: Optional[int] = None,
        min_price: Optional[float] = None, max_price: Optional[float] = None,
        limit: int = 20, offset: int = 0,
    ) -> List[dict]:
        stmt = select(Vehicle).options(joinedload(Vehicle.manufacturer))
        conditions = []
        if query:
            conditions.append(Vehicle.name.ilike(f"%{query}%"))
        if vehicle_type:
            conditions.append(Vehicle.type == vehicle_type)
        if category:
            conditions.append(Vehicle.category == category)
        if manufacturer_id:
            conditions.append(Vehicle.manufacturer_id == manufacturer_id)
        if min_year is not None:
            conditions.append(Vehicle.year >= min_year)
        if max_year is not None:
            conditions.append(Vehicle.year <= max_year)
        if min_price is not None:
            conditions.append(
                or_(Vehicle.price_range_max >= min_price, Vehicle.price_range_min >= min_price)
            )
        if max_price is not None:
            conditions.append(
                or_(Vehicle.price_range_min <= max_price, Vehicle.price_range_max <= max_price)
            )
        if conditions:
            stmt = stmt.where(and_(*conditions))
        stmt = stmt.order_by(Vehicle.year.desc()).offset(offset).limit(limit)
        result = await self.db.execute(stmt)
        vehicles = result.unique().scalars().all()
        return [
            {
                "id": str(v.id), "manufacturer_id": str(v.manufacturer_id),
                "name": v.name, "slug": v.slug, "year": v.year,
                "type": v.type, "category": v.category,
                "horsepower": v.horsepower, "top_speed": v.top_speed,
                "image_url": v.image_url,
                "manufacturer_name": v.manufacturer.name if v.manufacturer else None,
            }
            for v in vehicles
        ]

    async def get_vehicles_by_manufacturer(
        self, manufacturer_id: uuid.UUID, limit: int = 20, offset: int = 0,
    ) -> List[dict]:
        return await self.search_vehicles(manufacturer_id=manufacturer_id, limit=limit, offset=offset)

    async def get_vehicles_by_category(self, category: str, limit: int = 20, offset: int = 0) -> List[dict]:
        return await self.search_vehicles(category=category, limit=limit, offset=offset)

    async def compare_vehicles(self, vehicle_ids: List[uuid.UUID]) -> List[dict]:
        result = await self.db.execute(
            select(Vehicle)
            .options(joinedload(Vehicle.manufacturer), joinedload(Vehicle.variants))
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
                "price_range_min": v.price_range_min, "price_range_max": v.price_range_max,
                "image_url": v.image_url,
                "manufacturer": v.manufacturer.name if v.manufacturer else None,
            }
            for v in vehicles
        ]

    async def get_similar_vehicles(self, vehicle_id: uuid.UUID, limit: int = 6) -> List[dict]:
        result = await self.db.execute(
            select(Vehicle).where(Vehicle.id == vehicle_id)
        )
        vehicle = result.scalar_one_or_none()
        if not vehicle:
            return []
        return await self.search_vehicles(
            vehicle_type=vehicle.type, category=vehicle.category,
            limit=limit,
        )

    async def get_featured_vehicles(self, limit: int = 8) -> List[dict]:
        stmt = (
            select(Vehicle)
            .options(joinedload(Vehicle.manufacturer))
            .where(Vehicle.is_verified == True)
            .order_by(func.random())
            .limit(limit)
        )
        result = await self.db.execute(stmt)
        vehicles = result.unique().scalars().all()
        return [
            {
                "id": str(v.id), "name": v.name, "slug": v.slug,
                "year": v.year, "type": v.type, "category": v.category,
                "horsepower": v.horsepower, "image_url": v.image_url,
                "manufacturer_name": v.manufacturer.name if v.manufacturer else None,
            }
            for v in vehicles
        ]

    async def get_latest_vehicles(self, limit: int = 10) -> List[dict]:
        stmt = (
            select(Vehicle)
            .options(joinedload(Vehicle.manufacturer))
            .order_by(Vehicle.created_at.desc())
            .limit(limit)
        )
        result = await self.db.execute(stmt)
        vehicles = result.unique().scalars().all()
        return [
            {
                "id": str(v.id), "name": v.name, "slug": v.slug,
                "year": v.year, "image_url": v.image_url,
                "manufacturer_name": v.manufacturer.name if v.manufacturer else None,
            }
            for v in vehicles
        ]

    async def get_popular_vehicles(self, period: str = "all", limit: int = 10) -> List[dict]:
        return await self.get_featured_vehicles(limit=limit)
