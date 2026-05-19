import json
import os
from typing import Any, Dict

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.vehicle import Manufacturer, Track, Vehicle


class ImporterService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.data_path = settings.SEED_DATA_PATH

    def _load_json(self, filename: str) -> list:
        path = os.path.join(self.data_path, filename)
        if not os.path.exists(path):
            return []
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    async def import_manufacturers(self) -> int:
        data = self._load_json("manufacturers.json")
        count = 0
        for item in data:
            existing = await self.db.execute(
                select(Manufacturer).where(Manufacturer.slug == item.get("slug"))
            )
            if existing.scalar_one_or_none():
                continue
            mfr = Manufacturer(
                name=item["name"],
                slug=item.get("slug", item["name"].lower().replace(" ", "-")),
                logo_url=item.get("logo_url"),
                country=item.get("country"),
                founded_year=item.get("founded_year"),
                website=item.get("website"),
                description=item.get("description"),
                vehicle_types=item.get("vehicle_types"),
                is_verified=item.get("is_verified", False),
            )
            self.db.add(mfr)
            count += 1
        if count:
            await self.db.commit()
        return count

    async def import_vehicles(self) -> int:
        data = self._load_json("vehicles.json")
        count = 0
        for item in data:
            existing = await self.db.execute(
                select(Vehicle).where(Vehicle.slug == item.get("slug"))
            )
            if existing.scalar_one_or_none():
                continue
            vehicle = Vehicle(
                manufacturer_id=item["manufacturer_id"],
                name=item["name"],
                slug=item.get("slug", item["name"].lower().replace(" ", "-")),
                year=item["year"],
                type=item.get("type", "motorcycle"),
                category=item.get("category"),
                engine_type=item.get("engine_type"),
                displacement_cc=item.get("displacement_cc"),
                horsepower=item.get("horsepower"),
                torque=item.get("torque"),
                weight_kg=item.get("weight_kg"),
                top_speed=item.get("top_speed"),
                acceleration_0_100=item.get("acceleration_0_100"),
                price_range_min=item.get("price_range_min"),
                price_range_max=item.get("price_range_max"),
                description=item.get("description"),
                image_url=item.get("image_url"),
                gallery_urls=item.get("gallery_urls"),
                specs=item.get("specs"),
                is_electric=item.get("is_electric", False),
                is_verified=item.get("is_verified", False),
            )
            self.db.add(vehicle)
            count += 1
            if count % 1000 == 0:
                await self.db.commit()
        if count:
            await self.db.commit()
        return count

    async def import_tracks(self) -> int:
        data = self._load_json("tracks.json")
        count = 0
        for item in data:
            existing = await self.db.execute(
                select(Track).where(Track.slug == item.get("slug"))
            )
            if existing.scalar_one_or_none():
                continue
            track = Track(
                name=item["name"],
                slug=item.get("slug", item["name"].lower().replace(" ", "-")),
                location=item.get("location"),
                city=item.get("city"),
                country=item.get("country"),
                type=item.get("type", "road"),
                length_km=item.get("length_km"),
                turns=item.get("turns"),
                elevation_change=item.get("elevation_change"),
                surface_type=item.get("surface_type"),
                description=item.get("description"),
                image_url=item.get("image_url"),
                lap_record=item.get("lap_record"),
                lap_record_vehicle=item.get("lap_record_vehicle"),
                lap_record_driver=item.get("lap_record_driver"),
                lap_record_year=item.get("lap_record_year"),
                website=item.get("website"),
            )
            self.db.add(track)
            count += 1
        if count:
            await self.db.commit()
        return count

    async def check_seed_status(self) -> Dict[str, int]:
        mfr_count = await self.db.execute(select(func.count()).select_from(Manufacturer))
        veh_count = await self.db.execute(select(func.count()).select_from(Vehicle))
        trk_count = await self.db.execute(select(func.count()).select_from(Track))
        return {
            "manufacturers": mfr_count.scalar() or 0,
            "vehicles": veh_count.scalar() or 0,
            "tracks": trk_count.scalar() or 0,
        }
