import logging
import re
from typing import Any
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from common_pkg.database.session import async_session_maker
from common_pkg.models.vehicles import Company
from app.importers.base_importer import BaseImporter, slugify

logger = logging.getLogger("importer.car_company")


WIKIPEDIA_CATEGORIES = [
    "List_of_automobile_manufacturers",
    "List_of_car_brands",
    "List_of_motor_vehicle_manufacturers",
]

COUNTRY_MAP = {
    "united states": "USA", "usa": "USA", "u.s.": "USA", "u.s.a.": "USA",
    "united kingdom": "UK", "uk": "UK", "great britain": "UK", "england": "UK",
    "united arab emirates": "UAE", "uae": "UAE",
    "south korea": "South Korea", "korea": "South Korea",
}


class CarCompanyImporter(BaseImporter):
    source = "wikipedia_companies"

    async def fetch(self, **kwargs) -> list[dict]:
        companies = []
        categories = kwargs.get("categories", WIKIPEDIA_CATEGORIES)
        for cat in categories:
            try:
                items = await self._fetch_wikipedia_category(cat)
                companies.extend(items)
                logger.info("Fetched %d companies from %s", len(items), cat)
            except Exception as e:
                logger.warning("Failed to fetch %s: %s", cat, e)
        return companies

    async def _fetch_wikipedia_category(self, category: str) -> list[dict]:
        import httpx
        url = "https://en.wikipedia.org/w/api.php"
        params = {
            "action": "query",
            "format": "json",
            "list": "categorymembers",
            "cmtitle": f"Category:{category}",
            "cmlimit": "max",
            "cmtype": "page",
        }
        companies = []
        async with httpx.AsyncClient(timeout=30) as client:
            while True:
                resp = await client.get(url, params=params)
                data = resp.json()
                for member in data.get("query", {}).get("categorymembers", []):
                    title = member.get("title", "")
                    if ":" in title and not title.startswith("Category:"):
                        continue
                    if title.startswith("Category:"):
                        continue
                    title = title.replace("List of ", "").replace("manufacturers", "").strip()
                    if not title:
                        continue
                    companies.append({
                        "name": title,
                        "category": "automotive",
                        "subcategory": "car_manufacturer",
                        "import_source": "wikipedia",
                        "import_id": str(member.get("pageid", "")),
                    })
                cmcontinue = data.get("continue", {}).get("cmcontinue")
                if cmcontinue:
                    params["cmcontinue"] = cmcontinue
                else:
                    break
        return companies

    def normalize(self, raw: dict) -> dict | None:
        name = raw.get("name", "").strip()
        if not name or len(name) > 200:
            return None
        cleaned = self.clean(raw)
        cleaned["name"] = name
        cleaned["slug"] = slugify(name)
        cleaned["verified"] = False
        return cleaned

    async def find_existing(self, item: dict, session: AsyncSession) -> Any | None:
        slug = item.get("slug")
        if slug:
            result = await session.execute(
                select(Company).where(Company.slug == slug, Company.is_active == True)
            )
            return result.scalar_one_or_none()

        result = await session.execute(
            select(Company).where(Company.name == item.get("name"), Company.is_active == True)
        )
        return result.scalar_one_or_none()

    async def save(self, item: dict, session: AsyncSession) -> Any:
        company = Company(**item)
        session.add(company)
        await session.flush()
        return company

    async def update(self, existing: Company, item: dict, session: AsyncSession) -> Any:
        for key, val in item.items():
            if val is not None and key not in ("id", "created_at", "slug"):
                setattr(existing, key, val)
        await session.flush()
        return existing
