import re
import logging
from typing import Any
from sqlalchemy import select, or_, func
from sqlalchemy.ext.asyncio import AsyncSession
from common_pkg.database.session import async_session_maker
from common_pkg.models.vehicles import Company, VehicleModel
from app.importers.base_importer import BaseImporter, slugify

logger = logging.getLogger("importer.cycling")


CYCLING_BRANDS = [
    "List_of_Trek_bicycles",
    "List_of_Specialized_bicycle_models",
    "List_of_Giant_bicycles",
    "List_of_Cannondale_bicycles",
    "List_of_Pinarello_bicycles",
    "List_of_Colnago_bicycles",
    "List_of_Bianchi_bicycles",
    "List_of_Cervélo_bicycles",
    "List_of_Scott_bicycles",
    "List_of_Canyon_bicycles",
    "List_of_Look_bicycles",
    "List_of_Felt_bicycles",
    "List_of_BMC_bicycles",
    "List_of_Santa_Cruz_bicycles",
    "List_of_Yeti_bicycles",
]

FRAME_MATERIALS = ["carbon", "aluminum", "aluminium", "steel", "titanium", "chromoly", "magnesium"]
BIKE_TYPES = {
    "road": "Road", "racing": "Road", "aero": "Road",
    "mountain": "Mountain", "mtb": "Mountain", "downhill": "Mountain", "enduro": "Mountain", "trail": "Mountain", "xc": "Mountain",
    "gravel": "Gravel", "adventure": "Gravel",
    "hybrid": "Hybrid", "city": "Hybrid", "commuter": "Hybrid",
    "cyclocross": "Cyclocross", "cx": "Cyclocross",
    "track": "Track", "fixed": "Track", "fixie": "Track",
    "touring": "Touring",
    "electric": "E-Bike", "e-bike": "E-Bike", "ebike": "E-Bike",
    "folding": "Folding", "foldable": "Folding",
    "time trial": "Time Trial", "tt": "Time Trial", "triathlon": "Time Trial",
}


class CyclingImporter(BaseImporter):
    source = "wikipedia_cycling"
    batch_size = 200

    async def fetch(self, **kwargs) -> list[dict]:
        models = []
        categories = kwargs.get("categories", CYCLING_BRANDS)
        import_source = kwargs.get("source", "wikipedia")
        for cat in categories:
            try:
                items = await self._fetch_wikipedia_table(cat)
                brand_name = cat.replace("List_of_", "").replace("_bicycles", "").replace("_bicycle_models", "").replace("_", " ").title()
                for item in items:
                    item["company_name"] = brand_name
                    item["import_source"] = import_source
                models.extend(items)
                logger.info("Fetched %d bikes from %s", len(items), cat)
            except Exception as e:
                logger.warning("Failed to fetch %s: %s", cat, e)
        return models

    async def _fetch_wikipedia_table(self, page_title: str) -> list[dict]:
        import httpx
        url = "https://en.wikipedia.org/w/api.php"
        params = {
            "action": "parse",
            "page": page_title,
            "format": "json",
            "prop": "text",
            "section": "0",
        }
        items = []
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.get(url, params=params)
            data = resp.json()
            html = data.get("parse", {}).get("text", {}).get("*", "")
            tables = re.findall(r'<table[^>]*class="[^"]*wikitable[^"]*"[^>]*>(.*?)</table>', html, re.DOTALL | re.IGNORECASE)
            for table_html in tables:
                rows = re.findall(r'<tr>(.*?)</tr>', table_html, re.DOTALL)
                headers = []
                for i, row in enumerate(rows):
                    cells = re.findall(r'<(?:th|td)[^>]*>(.*?)</(?:th|td)>', row, re.DOTALL)
                    cells = [re.sub(r'<[^>]+>', '', c).strip() for c in cells]
                    if i == 0:
                        headers = [c.lower() for c in cells]
                        continue
                    if not cells or len(cells) < 2:
                        continue
                    item = {}
                    for j, cell in enumerate(cells):
                        if j < len(headers):
                            item[headers[j]] = cell
                    name = item.get("name") or item.get("model") or item.get("model name") or ""
                    if not name.strip():
                        continue
                    item["model_name"] = name.strip()
                    items.append(item)
        return items

    def normalize(self, raw: dict) -> dict | None:
        name = raw.get("model_name", "").strip()
        company = raw.get("company_name", "").strip()
        if not name or not company:
            return None

        cleaned = self.clean(raw)
        cleaned["model_name"] = name
        cleaned["company_name"] = company
        cleaned["category"] = "cycling"

        desc = (name + " " + str(raw.get("type") or raw.get("class") or raw.get("category") or "")).lower()
        for kw, bt in BIKE_TYPES.items():
            if kw in desc:
                cleaned["body_type"] = bt
                break
        if not cleaned.get("body_type"):
            cleaned["body_type"] = "Road"

        frame = str(raw.get("frame") or raw.get("material") or "").lower()
        for mat in FRAME_MATERIALS:
            if mat in frame:
                cleaned["engine_type"] = mat.title()
                break

        cleaned["year_start"] = self._extract_year(
            raw.get("year") or raw.get("model year") or raw.get("introduced")
        )

        weight_str = str(raw.get("weight") or "")
        m = re.search(r'(\d+\.?\d*)\s*(?:kg|kgs|lbs?|pounds?)', weight_str, re.IGNORECASE)
        if m:
            val = float(m.group(1))
            if "lb" in weight_str.lower() or "pound" in weight_str.lower():
                val = round(val * 0.453592)
            cleaned["weight_kg"] = int(val)

        if "electric" in name.lower() or "e-" in name.lower()[:3]:
            cleaned["fuel_type"] = "Electric"
            cleaned["engine_type"] = "Electric Motor"

        cleaned["transmission"] = "Derailleur"
        cleaned["drive_type"] = "Chain"
        cleaned["body_type"] = cleaned.get("body_type", "Road")

        return cleaned

    def _extract_year(self, val) -> int | None:
        if not val:
            return None
        years = re.findall(r'(\d{4})', str(val))
        return int(years[0]) if years else None

    async def find_existing(self, item: dict, session: AsyncSession) -> Any | None:
        name = item.get("model_name", "")
        company_name = item.get("company_name", "")
        if not name or not company_name:
            return None
        result = await session.execute(
            select(VehicleModel).join(Company, VehicleModel.company_id == Company.id).where(
                Company.name == company_name,
                VehicleModel.model_name == name,
                VehicleModel.is_active == True,
            )
        )
        return result.scalar_one_or_none()

    async def _resolve_company(self, name: str, session: AsyncSession) -> str | None:
        from common_pkg.models.vehicles import Company
        slug = slugify(name)
        result = await session.execute(
            select(Company).where(
                or_(Company.slug == slug, func.lower(Company.name) == name.lower()),
                Company.is_active == True,
            )
        )
        company = result.scalar_one_or_none()
        if company:
            return str(company.id)
        company = Company(name=name.strip(), slug=slug, category="cycling", subcategory="bicycle_manufacturer", verified=False)
        session.add(company)
        await session.flush()
        return str(company.id)

    async def save(self, item: dict, session: AsyncSession) -> Any:
        company_name = item.pop("company_name", "")
        if company_name:
            company_id = await self._resolve_company(company_name, session)
            if company_id:
                item["company_id"] = company_id
        model = VehicleModel(**item)
        session.add(model)
        await session.flush()
        return model

    async def update(self, existing: VehicleModel, item: dict, session: AsyncSession) -> Any:
        item.pop("company_name", None)
        for key, val in item.items():
            if val is not None and key not in ("id", "created_at", "model_name", "company_id"):
                setattr(existing, key, val)
        await session.flush()
        return existing
