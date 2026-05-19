import re
import logging
from typing import Any
from sqlalchemy import select, or_, func
from sqlalchemy.ext.asyncio import AsyncSession
from common_pkg.database.session import async_session_maker
from common_pkg.models.vehicles import Company, VehicleModel
from app.importers.base_importer import BaseImporter, slugify

logger = logging.getLogger("importer.truck")


TRUCK_BRANDS = [
    "Volvo_Trucks", "Scania_AB", "MAN_Truck_%26_Bus", "Daimler_Truck",
    "DAF_Trucks", "Iveco", "Renault_Trucks", "Peterbilt",
    "Kenworth", "Freightliner", "International_Harvester",
    "Mack_Trucks", "Western_Star", "Isuzu_Trucks",
    "Hino_Motors", "UD_Trucks", "Tata_Motors", "Ashok_Leyland",
    "Ford_Trucks", "Chevrolet_Trucks", "GMC_Trucks", "Ram_Trucks",
    "Toyota_Hilux", "Nissan_Navara", "Mitsubishi_Triton",
    "Ford_Ranger", "Chevrolet_Silverado", "GMC_Sierra",
    "Ram_Pickup", "Jeep_Gladiator",
]

TRUCK_WIKIPEDIA_LISTS = [
    f"List_of_{b}_vehicles" for b in TRUCK_BRANDS
]


class TruckImporter(BaseImporter):
    source = "wikipedia_trucks"
    batch_size = 200

    async def fetch(self, **kwargs) -> list[dict]:
        models = []
        categories = kwargs.get("categories", TRUCK_WIKIPEDIA_LISTS)
        import_source = kwargs.get("source", "wikipedia")
        for cat in categories:
            try:
                items = await self._fetch_wikipedia_table(cat)
                brand_name = cat.replace("List_of_", "").replace("_vehicles", "").replace("%26", "&").replace("_", " ")
                for item in items:
                    item["company_name"] = brand_name
                    item["import_source"] = import_source
                models.extend(items)
                logger.info("Fetched %d trucks from %s", len(items), cat)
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
                    name = item.get("name") or item.get("model") or item.get("col_0") or ""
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
        cleaned["category"] = "truck"

        body_type = "Pickup"
        if any(kw in name.lower() for kw in ["semi", "lorry", "dump", "concrete", "fire", "garbage", "tractor-trailer"]):
            body_type = "Commercial Truck"
        elif any(kw in name.lower() for kw in ["van", "sprinter", "transit"]):
            body_type = "Van"
        cleaned["body_type"] = body_type

        power_str = str(raw.get("power") or raw.get("horsepower") or raw.get("engine") or "")
        m = re.search(r'(\d{2,4})\s*(?:hp|bhp|ps)', power_str, re.IGNORECASE)
        if m:
            cleaned["horsepower"] = int(m.group(1))

        cleaned["year_start"] = self._extract_year(raw.get("year") or raw.get("production") or raw.get("years"))

        engine_str = str(raw.get("engine") or "").lower()
        for kw, et in [("v8", "V8"), ("v6", "V6"), ("diesel", "Diesel"), ("turbodiesel", "Diesel"), ("electric", "Electric")]:
            if kw in engine_str:
                cleaned["engine_type"] = et
                break

        fuel_str = str(raw.get("fuel") or raw.get("fuel_type") or "").lower()
        if "diesel" in fuel_str or "diesel" in engine_str:
            cleaned["fuel_type"] = "Diesel"
        elif "electric" in fuel_str:
            cleaned["fuel_type"] = "Electric"

        weight_str = str(raw.get("weight") or raw.get("gvwr") or raw.get("curb_weight") or "")
        m = re.search(r'(\d{4,6})\s*(?:kg|kgs|pounds?|lbs?)', weight_str, re.IGNORECASE)
        if m:
            cleaned["weight_kg"] = int(m.group(1))

        cleaned["transmission"] = "Automatic"
        cleaned["drive_type"] = "AWD"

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
        company = Company(name=name.strip(), slug=slug, category="automotive", subcategory="truck_manufacturer", verified=False)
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
