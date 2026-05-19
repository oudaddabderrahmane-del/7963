import uuid
from typing import Any, Dict, List, Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.vehicle import GarageCollection


class GarageService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_collection(
        self, user_id: uuid.UUID, name: str,
        description: Optional[str] = None, is_public: bool = True,
    ) -> GarageCollection:
        collection = GarageCollection(
            user_id=user_id, name=name,
            description=description, is_public=is_public,
            vehicles=[],
        )
        self.db.add(collection)
        await self.db.commit()
        await self.db.refresh(collection)
        return collection

    async def get_collection(self, collection_id: uuid.UUID) -> Optional[dict]:
        collection = await self.db.get(GarageCollection, collection_id)
        if not collection:
            return None
        return {
            "id": str(collection.id), "user_id": str(collection.user_id),
            "name": collection.name, "description": collection.description,
            "is_public": collection.is_public, "vehicles": collection.vehicles,
            "cover_url": collection.cover_url,
            "created_at": collection.created_at.isoformat() if collection.created_at else None,
            "updated_at": collection.updated_at.isoformat() if collection.updated_at else None,
        }

    async def add_vehicle(self, collection_id: uuid.UUID, vehicle_id: uuid.UUID) -> dict:
        collection = await self.db.get(GarageCollection, collection_id)
        if not collection:
            raise ValueError("Collection not found")
        vehicles = list(collection.vehicles or [])
        vehicle_str = str(vehicle_id)
        if vehicle_str not in vehicles:
            vehicles.append(vehicle_str)
        collection.vehicles = vehicles
        await self.db.commit()
        return await self.get_collection(collection_id)

    async def remove_vehicle(self, collection_id: uuid.UUID, vehicle_id: uuid.UUID) -> dict:
        collection = await self.db.get(GarageCollection, collection_id)
        if not collection:
            raise ValueError("Collection not found")
        vehicles = list(collection.vehicles or [])
        vehicle_str = str(vehicle_id)
        if vehicle_str in vehicles:
            vehicles.remove(vehicle_str)
        collection.vehicles = vehicles
        await self.db.commit()
        return await self.get_collection(collection_id)

    async def update_collection(self, collection_id: uuid.UUID, data: Dict[str, Any]) -> Optional[dict]:
        collection = await self.db.get(GarageCollection, collection_id)
        if not collection:
            return None
        for key, value in data.items():
            if hasattr(collection, key) and key not in ("id", "created_at"):
                setattr(collection, key, value)
        await self.db.commit()
        return await self.get_collection(collection_id)

    async def delete_collection(self, collection_id: uuid.UUID) -> bool:
        collection = await self.db.get(GarageCollection, collection_id)
        if not collection:
            return False
        await self.db.delete(collection)
        await self.db.commit()
        return True

    async def get_user_collections(self, user_id: uuid.UUID) -> List[dict]:
        result = await self.db.execute(
            select(GarageCollection)
            .where(GarageCollection.user_id == user_id)
            .order_by(GarageCollection.created_at.desc())
        )
        collections = result.scalars().all()
        return [
            {
                "id": str(c.id), "name": c.name, "description": c.description,
                "is_public": c.is_public, "vehicle_count": len(c.vehicles or []),
                "cover_url": c.cover_url,
                "created_at": c.created_at.isoformat() if c.created_at else None,
            }
            for c in collections
        ]

    async def get_public_collections(self, limit: int = 20, offset: int = 0) -> List[dict]:
        result = await self.db.execute(
            select(GarageCollection)
            .where(GarageCollection.is_public == True)
            .order_by(GarageCollection.created_at.desc())
            .offset(offset).limit(limit)
        )
        collections = result.scalars().all()
        return [
            {
                "id": str(c.id), "user_id": str(c.user_id), "name": c.name,
                "description": c.description, "vehicle_count": len(c.vehicles or []),
                "cover_url": c.cover_url,
            }
            for c in collections
        ]

    async def get_featured_collections(self, limit: int = 8) -> List[dict]:
        return await self.get_public_collections(limit=limit)
