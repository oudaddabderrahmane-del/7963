import math
from dataclasses import dataclass, field
from typing import Optional
from sqlalchemy import func, or_, select, text
from sqlalchemy.ext.asyncio import AsyncSession
from common_pkg.models.vehicles import Company, VehicleModel, Track


@dataclass
class CompanyFilter:
    search: Optional[str] = None
    country: Optional[str] = None
    category: Optional[str] = None
    verified: Optional[bool] = None


@dataclass
class ModelFilter:
    search: Optional[str] = None
    company_id: Optional[str] = None
    category: Optional[str] = None
    year_start: Optional[int] = None
    year_end: Optional[int] = None
    hp_min: Optional[int] = None
    hp_max: Optional[int] = None
    body_type: Optional[str] = None
    engine_type: Optional[str] = None
    fuel_type: Optional[str] = None
    transmission: Optional[str] = None
    drive_type: Optional[str] = None


class DatabaseService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def list_companies(self, filters: CompanyFilter = None, page: int = 1, page_size: int = 20, sort_by: str = "name"):
        query = select(Company).where(Company.is_active == True)

        if filters:
            if filters.search:
                like = f"%{filters.search.lower()}%"
                query = query.where(
                    or_(
                        func.lower(Company.name).like(like),
                        func.lower(Company.description).like(like),
                        func.lower(Company.country).like(like),
                    )
                )
            if filters.country:
                query = query.where(Company.country == filters.country)
            if filters.category:
                query = query.where(Company.category == filters.category)
            if filters.verified is not None:
                query = query.where(Company.verified == filters.verified)

        if sort_by == "name":
            query = query.order_by(Company.name.asc())
        elif sort_by == "founded_year":
            query = query.order_by(Company.founded_year.desc().nullslast())
        else:
            query = query.order_by(Company.name.asc())

        count_q = select(func.count()).select_from(query.subquery())
        total = (await self.db.execute(count_q)).scalar() or 0

        offset = (page - 1) * page_size
        query = query.offset(offset).limit(page_size)
        rows = (await self.db.execute(query)).scalars().all()
        return [r.to_dict() for r in rows], total

    async def get_company(self, company_id: str):
        row = await self.db.get(Company, company_id)
        return row.to_dict() if row else None

    async def list_models(self, filters: ModelFilter = None, page: int = 1, page_size: int = 20, sort_by: str = "model_name"):
        query = select(VehicleModel).where(VehicleModel.is_active == True)

        if filters:
            if filters.search:
                like = f"%{filters.search.lower()}%"
                query = query.where(
                    or_(
                        func.lower(VehicleModel.model_name).like(like),
                        func.lower(VehicleModel.trim).like(like),
                    )
                )
            if filters.company_id:
                query = query.where(VehicleModel.company_id == filters.company_id)
            if filters.category:
                query = query.where(VehicleModel.category == filters.category)
            if filters.year_start:
                query = query.where(VehicleModel.year_start >= filters.year_start)
            if filters.year_end:
                query = query.where(VehicleModel.year_end <= filters.year_end)
            if filters.hp_min:
                query = query.where(VehicleModel.horsepower >= filters.hp_min)
            if filters.hp_max:
                query = query.where(VehicleModel.horsepower <= filters.hp_max)
            if filters.body_type:
                query = query.where(VehicleModel.body_type == filters.body_type)
            if filters.engine_type:
                query = query.where(VehicleModel.engine_type == filters.engine_type)
            if filters.fuel_type:
                query = query.where(VehicleModel.fuel_type == filters.fuel_type)
            if filters.transmission:
                query = query.where(VehicleModel.transmission == filters.transmission)
            if filters.drive_type:
                query = query.where(VehicleModel.drive_type == filters.drive_type)

        if sort_by == "model_name":
            query = query.order_by(VehicleModel.model_name.asc())
        elif sort_by == "horsepower":
            query = query.order_by(VehicleModel.horsepower.desc().nullslast())
        elif sort_by == "year_start":
            query = query.order_by(VehicleModel.year_start.desc().nullslast())
        elif sort_by == "top_speed":
            query = query.order_by(VehicleModel.top_speed_kmh.desc().nullslast())
        else:
            query = query.order_by(VehicleModel.model_name.asc())

        count_q = select(func.count()).select_from(query.subquery())
        total = (await self.db.execute(count_q)).scalar() or 0

        offset = (page - 1) * page_size
        query = query.offset(offset).limit(page_size)
        rows = (await self.db.execute(query)).scalars().all()
        return [r.to_dict() for r in rows], total

    async def get_model(self, model_id: str):
        row = await self.db.get(VehicleModel, model_id)
        return row.to_dict() if row else None

    async def list_tracks(self, search: str = None, country: str = None, track_type: str = None, page: int = 1, page_size: int = 20, sort_by: str = "name"):
        query = select(Track).where(Track.is_active == True)

        if search:
            like = f"%{search.lower()}%"
            query = query.where(
                or_(
                    func.lower(Track.name).like(like),
                    func.lower(Track.country).like(like),
                    func.lower(Track.city).like(like),
                )
            )
        if country:
            query = query.where(Track.country == country)
        if track_type:
            query = query.where(Track.track_type == track_type)

        query = query.order_by(Track.name.asc())

        count_q = select(func.count()).select_from(query.subquery())
        total = (await self.db.execute(count_q)).scalar() or 0

        offset = (page - 1) * page_size
        query = query.offset(offset).limit(page_size)
        rows = (await self.db.execute(query)).scalars().all()
        return [r.to_dict() for r in rows], total

    async def get_track(self, track_id: str):
        row = await self.db.get(Track, track_id)
        return row.to_dict() if row else None

    async def autocomplete(self, query_str: str, limit: int = 8):
        like = f"%{query_str.lower()}%"
        models_q = select(VehicleModel.model_name).where(
            VehicleModel.is_active == True,
            func.lower(VehicleModel.model_name).like(like),
        ).distinct().limit(limit)
        models = (await self.db.execute(models_q)).scalars().all()

        companies_q = select(Company.name).where(
            Company.is_active == True,
            func.lower(Company.name).like(like),
        ).limit(limit)
        companies = (await self.db.execute(companies_q)).scalars().all()

        return {
            "models": list(set(models)),
            "companies": list(set(companies)),
        }

    async def get_stats(self):
        companies = (await self.db.execute(select(func.count(Company.id)).where(Company.is_active == True))).scalar() or 0
        models = (await self.db.execute(select(func.count(VehicleModel.id)).where(VehicleModel.is_active == True))).scalar() or 0
        tracks = (await self.db.execute(select(func.count(Track.id)).where(Track.is_active == True))).scalar() or 0

        categories = (await self.db.execute(
            select(VehicleModel.category, func.count(VehicleModel.id).label("count"))
            .where(VehicleModel.is_active == True, VehicleModel.category.isnot(None))
            .group_by(VehicleModel.category).order_by(func.count(VehicleModel.id).desc()).limit(10)
        )).all()

        top_hp = (await self.db.execute(
            select(VehicleModel.model_name, VehicleModel.horsepower)
            .where(VehicleModel.is_active == True, VehicleModel.horsepower.isnot(None))
            .order_by(VehicleModel.horsepower.desc()).limit(5)
        )).all()

        return {
            "companies": companies,
            "models": models,
            "tracks": tracks,
            "top_categories": [{"category": c[0], "count": c[1]} for c in categories],
            "top_hp_models": [{"name": m[0], "hp": m[1]} for m in top_hp],
        }

    async def merge_companies(self, source_id: str, target_id: str):
        source = await self.db.get(Company, source_id)
        target = await self.db.get(Company, target_id)
        if not source or not target:
            return {"error": "One or both companies not found"}

        await self.db.execute(
            text("UPDATE vehicle_models SET company_id = :target WHERE company_id = :source"),
            {"target": target_id, "source": source_id},
        )
        source.is_active = False
        await self.db.commit()
        return {"merged": True, "target": target.name, "models_transferred": True}

    async def get_admin_queue(self):
        return {"status": "idle", "pending": 0}

    async def list_imports(self, page: int = 1, page_size: int = 20):
        return [], 0
