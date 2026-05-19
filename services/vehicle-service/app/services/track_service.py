import uuid
import math
from typing import List, Optional

from sqlalchemy import and_, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.models.vehicle import LapTime, Track


class TrackService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_track(self, slug: str) -> Optional[dict]:
        result = await self.db.execute(
            select(Track).where(Track.slug == slug)
        )
        track = result.scalar_one_or_none()
        if not track:
            return None
        return {
            "id": str(track.id), "name": track.name, "slug": track.slug,
            "location": track.location, "city": track.city, "country": track.country,
            "type": track.type, "length_km": track.length_km, "turns": track.turns,
            "elevation_change": track.elevation_change, "surface_type": track.surface_type,
            "description": track.description, "image_url": track.image_url,
            "lap_record": track.lap_record, "lap_record_vehicle": track.lap_record_vehicle,
            "lap_record_driver": track.lap_record_driver, "lap_record_year": track.lap_record_year,
            "website": track.website,
            "created_at": track.created_at.isoformat() if track.created_at else None,
        }

    async def search_tracks(
        self, query: Optional[str] = None,
        track_type: Optional[str] = None, country: Optional[str] = None,
        limit: int = 20, offset: int = 0,
    ) -> List[dict]:
        stmt = select(Track)
        conditions = []
        if query:
            conditions.append(Track.name.ilike(f"%{query}%"))
        if track_type:
            conditions.append(Track.type == track_type)
        if country:
            conditions.append(Track.country.ilike(f"%{country}%"))
        if conditions:
            stmt = stmt.where(and_(*conditions))
        stmt = stmt.order_by(Track.name.asc()).offset(offset).limit(limit)
        result = await self.db.execute(stmt)
        tracks = result.scalars().all()
        return [
            {
                "id": str(t.id), "name": t.name, "slug": t.slug,
                "location": t.location, "country": t.country,
                "type": t.type, "length_km": t.length_km, "turns": t.turns,
            }
            for t in tracks
        ]

    async def get_tracks_by_country(self, country: str) -> List[dict]:
        return await self.search_tracks(country=country)

    async def get_tracks_by_type(self, track_type: str) -> List[dict]:
        return await self.search_tracks(track_type=track_type)

    async def get_rankings(
        self, track_slug: str, vehicle_type: Optional[str] = None, limit: int = 50,
    ) -> List[dict]:
        track_result = await self.db.execute(
            select(Track).where(Track.slug == track_slug)
        )
        track = track_result.scalar_one_or_none()
        if not track:
            return []
        stmt = (
            select(LapTime)
            .where(LapTime.track_id == track.id)
            .order_by(LapTime.time_seconds.asc())
            .limit(limit)
        )
        if vehicle_type:
            stmt = stmt.join(LapTime.vehicle).where(Vehicle.type == vehicle_type)
        result = await self.db.execute(stmt)
        laps = result.scalars().all()
        return [
            {
                "id": str(l.id), "vehicle_id": str(l.vehicle_id),
                "user_id": str(l.user_id), "time_seconds": l.time_seconds,
                "conditions": l.conditions, "date": l.date.isoformat() if l.date else None,
                "is_verified": l.is_verified,
            }
            for l in laps
        ]

    async def get_nurburgring_rankings(self, limit: int = 50) -> List[dict]:
        return await self.get_rankings("nurburgring-nordschleife", limit=limit)

    async def get_track_records(self, track_slug: str) -> dict:
        track_result = await self.db.execute(
            select(Track).where(Track.slug == track_slug)
        )
        track = track_result.scalar_one_or_none()
        if not track:
            return {}
        result = await self.db.execute(
            select(LapTime)
            .where(LapTime.track_id == track.id, LapTime.is_verified == True)
            .order_by(LapTime.time_seconds.asc())
            .limit(10)
        )
        laps = result.scalars().all()
        return {
            "track": track.name,
            "overall_record": track.lap_record,
            "record_vehicle": track.lap_record_vehicle,
            "record_driver": track.lap_record_driver,
            "top_times": [
                {
                    "time_seconds": l.time_seconds, "vehicle_id": str(l.vehicle_id),
                    "user_id": str(l.user_id), "conditions": l.conditions,
                }
                for l in laps
            ],
        }

    async def get_nearby_tracks(self, lat: float, lng: float, radius_km: float = 100) -> List[dict]:
        tracks = await self.search_tracks(limit=100)
        nearby = []
        for t in tracks:
            if t.get("latitude") is not None and t.get("longitude") is not None:
                dist = self._haversine(lat, lng, t["latitude"], t["longitude"])
                if dist <= radius_km:
                    t["distance_km"] = round(dist, 1)
                    nearby.append(t)
        return sorted(nearby, key=lambda x: x.get("distance_km", 9999))[:50]

    def _haversine(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        R = 6371
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        a = math.sin(dlat / 2) ** 2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        return R * c
