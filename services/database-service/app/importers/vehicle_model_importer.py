import logging
import re
from typing import Any
from sqlalchemy import select, or_
from sqlalchemy.ext.asyncio import AsyncSession
from common_pkg.database.session import async_session_maker
from common_pkg.models.vehicles import Company, VehicleModel
from app.importers.base_importer import BaseImporter, slugify, fingerprint

logger = logging.getLogger("importer.vehicle_model")


WIKIPEDIA_CAR_MODEL_LISTS = [
    "List_of_BMW_vehicles",
    "List_of_Mercedes-Benz_vehicles",
    "List_of_Audi_vehicles",
    "List_of_Volkswagen_vehicles",
    "List_of_Porsche_vehicles",
    "List_of_Ferrari_vehicles",
    "List_of_Lamborghini_vehicles",
    "List_of_McLaren_vehicles",
    "List_of_Aston_Martin_vehicles",
    "List_of_Bugatti_vehicles",
    "List_of_Tesla_vehicles",
    "List_of_Toyota_vehicles",
    "List_of_Honda_vehicles",
    "List_of_Nissan_vehicles",
    "List_of_Ford_vehicles",
    "List_of_Chevrolet_vehicles",
    "List_of_Dodge_vehicles",
    "List_of_Jeep_vehicles",
    "List_of_Subaru_vehicles",
    "List_of_Mazda_vehicles",
    "List_of_Hyundai_vehicles",
    "List_of_Kia_vehicles",
    "List_of_Lexus_vehicles",
    "List_of_Acura_vehicles",
    "List_of_Koenigsegg_vehicles",
    "List_of_Pagani_vehicles",
]

BODY_TYPE_KEYWORDS = {
    "sedan": "Sedan", "saloon": "Sedan",
    "coupe": "Coupe", "coupé": "Coupe",
    "convertible": "Convertible", "cabriolet": "Convertible", "spider": "Convertible", "spyder": "Convertible",
    "hatchback": "Hatchback",
    "suv": "SUV", "s.u.v": "SUV", "crossover": "SUV",
    "wagon": "Wagon", "estate": "Wagon", "touring": "Wagon",
    "pickup": "Pickup", "pick-up": "Pickup", "ute": "Pickup",
    "van": "Van", "minivan": "Van", "mpv": "Van",
    "roadster": "Roadster",
    "fastback": "Fastback",
    "targa": "Targa",
    "limousine": "Limousine",
    "supercar": "Supercar", "hypercar": "Supercar",
    "off-road": "Off-Road", "4x4": "Off-Road",
}

ENGINE_TYPE_MAP = {
    "v8": "V8", "v6": "V6", "v10": "V10", "v12": "V12",
    "inline-4": "Inline-4", "inline4": "Inline-4", "i4": "Inline-4", "l4": "Inline-4",
    "inline-6": "Inline-6", "inline6": "Inline-6", "i6": "Inline-6", "l6": "Inline-6",
    "flat-4": "Flat-4", "flat4": "Flat-4", "boxer-4": "Flat-4",
    "flat-6": "Flat-6", "flat6": "Flat-6", "boxer-6": "Flat-6",
    "electric": "Electric", "ev": "Electric", "electric motor": "Electric",
    "hybrid": "Hybrid", "hybrid engine": "Hybrid",
    "diesel": "Diesel", "turbodiesel": "Diesel", "tdi": "Diesel",
    "rotary": "Rotary", "wankel": "Rotary",
    "w12": "W12", "w16": "W16",
    "twin-turbo": "Twin-Turbo", "biturbo": "Twin-Turbo", "tt": "Twin-Turbo",
    "turbocharged": "Turbocharged", "turbo": "Turbocharged",
    "supercharged": "Supercharged", "supercharger": "Supercharged",
}

FUEL_MAP = {
    "gasoline": "Gasoline", "petrol": "Gasoline", "gas": "Gasoline",
    "diesel": "Diesel",
    "electric": "Electric",
    "hybrid": "Hybrid", "hybrid gasoline": "Hybrid", "petrol hybrid": "Hybrid",
    "plug-in hybrid": "Plug-in Hybrid", "phev": "Plug-in Hybrid",
    "hydrogen": "Hydrogen", "fuel cell": "Hydrogen",
    "ethanol": "Ethanol", "e85": "Ethanol",
    "biodiesel": "Biodiesel",
}

DRIVE_MAP = {
    "fwd": "FWD", "front-wheel drive": "FWD", "front": "FWD",
    "rwd": "RWD", "rear-wheel drive": "RWD", "rear": "RWD",
    "awd": "AWD", "all-wheel drive": "AWD", "4wd": "AWD", "4x4": "AWD",
    "4matic": "AWD", "quattro": "AWD", "xdrive": "AWD",
}

TRANSMISSION_MAP = {
    "manual": "Manual", "mt": "Manual", "stick": "Manual",
    "automatic": "Automatic", "at": "Automatic", "auto": "Automatic",
    "dsg": "Dual-Clutch", "dct": "Dual-Clutch", "dual-clutch": "Dual-Clutch",
    "cvt": "CVT", "continuously variable": "CVT",
    "semi-automatic": "Semi-Automatic", "amt": "Semi-Automatic", "sequential": "Semi-Automatic",
    "smt": "Semi-Automatic", "flappy paddle": "Semi-Automatic",
}

CATEGORY_MAP = {
    "sedan": "car", "coupe": "car", "convertible": "car", "hatchback": "car",
    "suv": "car", "wagon": "car", "pickup": "car", "van": "car",
    "roadster": "car", "supercar": "car", "hypercar": "car",
    "sports car": "car", "muscle car": "car", "pony car": "car",
    "luxury car": "car", "compact car": "car", "economy car": "car",
    "concept car": "car", "race car": "car",
    "gt": "car", "gt3": "car", "formula": "car", "rally": "car",
    "drift": "car", "electric": "car", "off-road": "car",
    "truck": "truck", "lorry": "truck", "semi": "truck",
    "motorcycle": "motorcycle", "bike": "motorcycle", "scooter": "motorcycle",
    "bicycle": "cycling", "ebike": "cycling", "e-bike": "cycling",
}


def extract_hp(text: str) -> int | None:
    if not text:
        return None
    matches = re.findall(r'(\d{2,4})\s*(?:hp|bhp|ps|horsepower)', text, re.IGNORECASE)
    if matches:
        return int(matches[0])
    matches = re.findall(r'(\d{2,4})\s*(?:kW)', text, re.IGNORECASE)
    if matches:
        return int(int(matches[0]) * 1.341)
    return None


def extract_top_speed(text: str) -> int | None:
    if not text:
        return None
    m = re.search(r'(\d{2,3})\s*(?:km/h|kph|mph)', text, re.IGNORECASE)
    if m:
        return int(m.group(1))
    return None


def extract_weight(text: str) -> int | None:
    if not text:
        return None
    m = re.search(r'(\d{3,4})\s*(?:kg|kgs|kilograms?)', text, re.IGNORECASE)
    if m:
        return int(m.group(1))
    return None


def extract_acceleration(text: str) -> float | None:
    if not text:
        return None
    m = re.search(r'(\d\.?\d*)\s*(?:s|sec|seconds?)\s*(?:0[-\s]?100|0[-\s]?60)', text, re.IGNORECASE)
    if m:
        return float(m.group(1))
    m = re.search(r'0[-\s]?(?:100|60)\s*(?:km/h|mph)?\s*(?:in|:)?\s*(\d\.?\d*)', text, re.IGNORECASE)
    if m:
        return float(m.group(1))
    return None


class VehicleModelImporter(BaseImporter):
    source = "wikipedia_models"
    batch_size = 200

    async def fetch(self, **kwargs) -> list[dict]:
        models = []
        categories = kwargs.get("categories", WIKIPEDIA_CAR_MODEL_LISTS)
        import_source = kwargs.get("source", "wikipedia")
        for cat in categories:
            try:
                items = await self._fetch_wikipedia_table(cat)
                brand_name = cat.replace("List_of_", "").replace("_vehicles", "").replace("_", " ")
                for item in items:
                    item["company_name"] = brand_name
                    item["import_source"] = import_source
                models.extend(items)
                logger.info("Fetched %d models from %s", len(items), cat)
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
            "prop": "text|links",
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
                        else:
                            item[f"col_{j}"] = cell

                    name = (item.get("name") or item.get("model") or item.get("col_0") or "").strip()
                    if not name or name.startswith("!"):
                        continue
                    item["model_name"] = name
                    items.append(item)

            links = data.get("parse", {}).get("links", [])
            for link in links:
                title = link.get("*", "")
                if ":" in title:
                    continue
                if not any(x in items for x in [title]):
                    pass

        return items

    def normalize(self, raw: dict) -> dict | None:
        name = raw.get("model_name", "").strip()
        company_name = raw.get("company_name", "").strip()
        if not name or not company_name:
            return None

        cleaned = self.clean(raw)
        cleaned["model_name"] = name
        body = raw.get("body_style") or raw.get("body_type") or raw.get("class") or raw.get("type") or ""
        if body:
            for kw, bt in BODY_TYPE_KEYWORDS.items():
                if kw in body.lower():
                    cleaned["body_type"] = bt
                    break
            else:
                cleaned["body_type"] = body.strip().title()

        for cat_key, cat_val in CATEGORY_MAP.items():
            body_lower = body.lower()
            name_lower = name.lower()
            if cat_key in body_lower or cat_key in name_lower:
                cleaned["category"] = cat_val
                break
        if not cleaned.get("category"):
            cleaned["category"] = "car"

        cleaned["horsepower"] = extract_hp(str(raw.get("power") or raw.get("engine") or raw.get("specs") or "")) or \
                                extract_hp(str(raw.get("hp") or ""))

        cleaned["top_speed_kmh"] = extract_top_speed(str(raw.get("top_speed") or raw.get("speed") or ""))

        cleaned["weight_kg"] = extract_weight(str(raw.get("weight") or raw.get("curb_weight") or ""))

        cleaned["zero_to_hundred"] = extract_acceleration(
            str(raw.get("acceleration") or raw.get("0-100") or raw.get("0_100") or "")
        )

        engine_str = str(raw.get("engine") or "").lower()
        for kw, et in ENGINE_TYPE_MAP.items():
            if kw in engine_str:
                cleaned["engine_type"] = et
                break

        fuel_str = str(raw.get("fuel") or raw.get("fuel_type") or "").lower()
        for kw, ft in FUEL_MAP.items():
            if kw in fuel_str:
                cleaned["fuel_type"] = ft
                break

        drive_str = str(raw.get("drivetrain") or raw.get("drive") or "").lower()
        for kw, dt in DRIVE_MAP.items():
            if kw in drive_str:
                cleaned["drive_type"] = dt
                break

        trans_str = str(raw.get("transmission") or "").lower()
        for kw, tr in TRANSMISSION_MAP.items():
            if kw in trans_str:
                cleaned["transmission"] = tr
                break

        year = raw.get("year") or raw.get("years") or raw.get("production") or ""
        if year:
            years = re.findall(r'(\d{4})', str(year))
            if years:
                cleaned["year_start"] = int(years[0])
                if len(years) > 1:
                    cleaned["year_end"] = int(years[-1])

        cleaned["slug"] = slugify(name)

        return cleaned

    async def _resolve_company(self, company_name: str, session: AsyncSession) -> str | None:
        from common_pkg.models.vehicles import Company
        name_lower = company_name.lower().strip()
        slug = slugify(company_name)

        result = await session.execute(
            select(Company).where(
                or_(
                    Company.slug == slug,
                    func.lower(Company.name) == name_lower,
                ),
                Company.is_active == True,
            )
        )
        company = result.scalar_one_or_none()
        if company:
            return str(company.id)

        company = Company(
            name=company_name.strip(),
            slug=slug,
            category="automotive",
            subcategory="car_manufacturer",
            import_source=self.source,
            verified=False,
        )
        session.add(company)
        await session.flush()
        logger.info("Auto-created company: %s", company_name)
        return str(company.id)

    async def find_existing(self, item: dict, session: AsyncSession) -> Any | None:
        name = item.get("model_name", "")
        company_name = item.get("company_name", "")
        if not name or not company_name:
            return None

        slug = slugify(name)
        result = await session.execute(
            select(VehicleModel).join(Company, VehicleModel.company_id == Company.id).where(
                Company.name == company_name,
                or_(
                    VehicleModel.model_name == name,
                    VehicleModel.slug == slug,
                ),
                VehicleModel.is_active == True,
            )
        )
        return result.scalar_one_or_none()

    async def save(self, item: dict, session: AsyncSession) -> Any:
        company_name = item.pop("company_name", "")
        if company_name:
            company_id = await self._resolve_company(company_name, session)
            if company_id:
                item["company_id"] = company_id

        item.pop("slug", None)
        model = VehicleModel(**item)
        session.add(model)
        await session.flush()
        return model

    async def update(self, existing: VehicleModel, item: dict, session: AsyncSession) -> Any:
        item.pop("company_name", None)
        item.pop("slug", None)
        for key, val in item.items():
            if val is not None and key not in ("id", "created_at", "model_name", "company_id"):
                setattr(existing, key, val)
        await session.flush()
        return existing
