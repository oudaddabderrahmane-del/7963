import logging
import re
from typing import Any
from sqlalchemy import select, func, or_
from sqlalchemy.ext.asyncio import AsyncSession
from common_pkg.database.session import async_session_maker
from common_pkg.models.vehicles import Company, VehicleModel, Track

logger = logging.getLogger("dedup_service")


def normalize_name(name: str) -> str:
    name = name.lower().strip()
    name = re.sub(r"[^\w\s]", "", name)
    name = re.sub(r"\s+", " ", name)
    return name.strip()


def tokenize(name: str) -> set[str]:
    return set(normalize_name(name).split())


def jaccard_similarity(a: str, b: str) -> float:
    ta, tb = tokenize(a), tokenize(b)
    if not ta and not tb:
        return 1.0
    intersection = ta & tb
    union = ta | tb
    return len(intersection) / len(union)


def score_pair(name_a: str, name_b: str) -> float:
    na = normalize_name(name_a)
    nb = normalize_name(name_b)
    if na == nb:
        return 1.0
    if na in nb or nb in na:
        return 0.85
    jac = jaccard_similarity(na, nb)
    if jac >= 0.6:
        return jac
    return 0.0


class DeduplicationService:
    def __init__(self):
        self.similarity_threshold = 0.75

    async def find_company_duplicates(self, session: AsyncSession | None = None) -> list[tuple[Company, Company, float]]:
        async with async_session_maker() as s:
            companies = (await s.execute(
                select(Company).where(Company.is_active == True)
            )).scalars().all()

            dupes = []
            seen = set()
            for i, a in enumerate(companies):
                if a.id in seen:
                    continue
                for b in companies[i + 1:]:
                    if b.id in seen:
                        continue
                    score = score_pair(a.name, b.name)
                    if score >= self.similarity_threshold:
                        dupes.append((a, b, score))
                        seen.add(b.id)
                seen.add(a.id)
            return dupes

    async def find_model_duplicates(self, company_id: str | None = None, session: AsyncSession | None = None) -> list[tuple[VehicleModel, VehicleModel, float]]:
        async with async_session_maker() as s:
            q = select(VehicleModel).where(VehicleModel.is_active == True)
            if company_id:
                q = q.where(VehicleModel.company_id == company_id)
            models = (await s.execute(q)).scalars().all()

            dupes = []
            seen = set()
            for i, a in enumerate(models):
                if a.id in seen:
                    continue
                for b in models[i + 1:]:
                    if b.id in seen:
                        continue
                    if a.company_id != b.company_id:
                        continue
                    score = score_pair(a.model_name, b.model_name)
                    if a.trim and b.trim and a.trim == b.trim:
                        score = max(score, 0.8)
                    if score >= self.similarity_threshold:
                        dupes.append((a, b, score))
                        seen.add(b.id)
                seen.add(a.id)
            return dupes

    async def find_track_duplicates(self, session: AsyncSession | None = None) -> list[tuple[Track, Track, float]]:
        async with async_session_maker() as s:
            tracks = (await s.execute(
                select(Track).where(Track.is_active == True)
            )).scalars().all()

            dupes = []
            seen = set()
            for i, a in enumerate(tracks):
                if a.id in seen:
                    continue
                for b in tracks[i + 1:]:
                    if b.id in seen:
                        continue
                    score = score_pair(a.name, b.name)
                    if a.country and b.country and a.country == b.country:
                        score = max(score, 0.7)
                    if score >= self.similarity_threshold:
                        dupes.append((a, b, score))
                        seen.add(b.id)
                seen.add(a.id)
            return dupes

    async def merge_duplicates(self, source_id: str, target_id: str, model_type: str) -> dict:
        async with async_session_maker() as session:
            if model_type == "company":
                source = await session.get(Company, source_id)
                target = await session.get(Company, target_id)
            elif model_type == "model":
                source = await session.get(VehicleModel, source_id)
                target = await session.get(VehicleModel, target_id)
            else:
                source = await session.get(Track, source_id)
                target = await session.get(Track, target_id)

            if not source or not target:
                return {"error": "One or both records not found", "merged": False}

            if model_type == "company":
                await session.execute(
                    VehicleModel.__table__.update()
                    .where(VehicleModel.company_id == source_id)
                    .values(company_id=target_id)
                )

            source_dict = source.to_dict()
            target_dict = target.to_dict()
            for key in source_dict:
                if key in ("id", "created_at", "is_active"):
                    continue
                source_val = getattr(source, key, None)
                target_val = getattr(target, key, None)
                if source_val and not target_val:
                    setattr(target, key, source_val)

            source.is_active = False
            await session.commit()
            return {"merged": True, "target_id": target_id, "source_id": source_id}

    async def find_and_report(self) -> dict:
        companies = await self.find_company_duplicates()
        models = await self.find_model_duplicates()
        tracks = await self.find_track_duplicates()
        return {
            "company_duplicates": [(c[0].id, c[1].id, round(c[2], 3)) for c in companies[:50]],
            "model_duplicates": [(m[0].id, m[1].id, round(m[2], 3)) for m in models[:50]],
            "track_duplicates": [(t[0].id, t[1].id, round(t[2], 3)) for t in tracks[:50]],
            "company_count": len(companies),
            "model_count": len(models),
            "track_count": len(tracks),
        }


dedup_service = DeduplicationService()
