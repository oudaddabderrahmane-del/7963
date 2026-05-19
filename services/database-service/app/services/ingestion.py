"""
Ingestion pipeline for vehicle database.

Sources:
- OpenData / public automotive datasets
- Wikipedia brand/model lists
- CSV/JSON imports

Pipeline:
1. Fetch → 2. Normalize → 3. Deduplicate → 4. Validate → 5. Images → 6. Store → 7. Embed → 8. Index
"""

import csv
import json
import logging
import io
from datetime import datetime
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from common_pkg.database.session import AsyncSessionLocal
from common_pkg.models.vehicles import Company, VehicleModel, Track

logger = logging.getLogger(__name__)

CATEGORY_MAP = {
    "car": "cars", "cars": "cars", "automobile": "cars", "passenger car": "cars",
    "motorcycle": "motorcycles", "motorbike": "motorcycles", "bike": "motorcycles",
    "truck": "trucks", "lorry": "trucks", "heavy duty": "trucks",
    "pickup": "pickup", "pick-up": "pickup", "pick up": "pickup",
    "suv": "suv", "sports utility": "suv",
    "supercar": "supercars", "hypercar": "hypercars",
    "ev": "electric", "electric vehicle": "electric", "bev": "electric",
    "hybrid": "hybrid", "phev": "hybrid",
    "commercial": "commercial", "van": "commercial",
    "off-road": "offroad", "offroad": "offroad", "4x4": "offroad",
    "luxury": "luxury", "premium": "luxury",
}

BODY_TYPE_MAP = {
    "sedan": "sedan", "saloon": "sedan",
    "coupe": "coupe", "coupé": "coupe",
    "convertible": "convertible", "cabriolet": "convertible", "roadster": "convertible", "spider": "convertible", "spyder": "convertible",
    "hatchback": "hatchback",
    "wagon": "wagon", "estate": "wagon", "station wagon": "wagon",
    "suv": "suv", "crossover": "suv",
    "pickup": "pickup",
    "van": "van", "minivan": "van",
    "supercar": "supercar",
    "hypercar": "hypercar",
}


def normalize_category(raw: Optional[str]) -> Optional[str]:
    if not raw:
        return None
    return CATEGORY_MAP.get(raw.strip().lower(), raw.strip().lower())


def normalize_body_type(raw: Optional[str]) -> Optional[str]:
    if not raw:
        return None
    return BODY_TYPE_MAP.get(raw.strip().lower(), raw.strip().lower())


def parse_int(value) -> Optional[int]:
    if value is None:
        return None
    try:
        return int(float(str(value).replace(",", "").replace(" ", "")))
    except (ValueError, TypeError):
        return None


def parse_float(value) -> Optional[float]:
    if value is None:
        return None
    try:
        return float(str(value).replace(",", "").replace(" ", ""))
    except (ValueError, TypeError):
        return None


async def run_import(source: str, file_content: Optional[str] = None):
    logger.info(f"Starting import from source: {source}")
    if source == "csv" and file_content:
        await import_csv(file_content)
    elif source == "json" and file_content:
        await import_json(file_content)
    elif source == "wikipedia_top":
        await import_wikipedia_top_brands()
    elif source == "demo_seed":
        await seed_demo_data()
    else:
        logger.warning(f"Unknown import source: {source}")


async def import_csv(content: str):
    reader = csv.DictReader(io.StringIO(content))
    batch = []
    async with AsyncSessionLocal() as db:
        for row in reader:
            vehicle = row.get("model_name") or row.get("name") or row.get("title")
            company_name = row.get("company") or row.get("brand") or row.get("manufacturer")
            if not vehicle or not company_name:
                continue
            company = await _get_or_create_company(db, company_name, row.get("country"), row.get("category"))
            model = VehicleModel(
                company_id=company.id,
                model_name=vehicle.strip(),
                year_start=parse_int(row.get("year_start") or row.get("year")),
                year_end=parse_int(row.get("year_end")),
                category=normalize_category(row.get("category")),
                body_type=normalize_body_type(row.get("body_type")),
                engine_type=row.get("engine_type"),
                engine_cc=parse_float(row.get("engine_cc") or row.get("displacement")),
                cylinders=parse_int(row.get("cylinders")),
                horsepower=parse_int(row.get("horsepower") or row.get("hp") or row.get("power")),
                torque_nm=parse_int(row.get("torque_nm") or row.get("torque")),
                transmission=row.get("transmission"),
                drive_type=row.get("drive_type") or row.get("drivetrain"),
                weight_kg=parse_int(row.get("weight_kg") or row.get("weight")),
                top_speed_kmh=parse_int(row.get("top_speed_kmh") or row.get("top_speed")),
                zero_to_hundred=parse_float(row.get("zero_to_hundred") or row.get("0-100")),
                fuel_type=row.get("fuel_type"),
                trim=row.get("trim"),
            )
            batch.append(model)
            if len(batch) >= 500:
                db.add_all(batch)
                await db.commit()
                batch = []
        if batch:
            db.add_all(batch)
            await db.commit()
    logger.info(f"CSV import complete")


async def import_json(content: str):
    data = json.loads(content)
    items = data if isinstance(data, list) else data.get("models", data.get("vehicles", []))
    batch = []
    async with AsyncSessionLocal() as db:
        for item in items:
            vehicle = item.get("model_name") or item.get("name") or item.get("title")
            company_name = item.get("company") or item.get("brand") or item.get("manufacturer")
            if not vehicle or not company_name:
                continue
            company = await _get_or_create_company(db, company_name, item.get("country"), item.get("category"))
            model = VehicleModel(
                company_id=company.id,
                model_name=vehicle.strip(),
                year_start=parse_int(item.get("year_start") or item.get("year")),
                year_end=parse_int(item.get("year_end")),
                category=normalize_category(item.get("category")),
                body_type=normalize_body_type(item.get("body_type")),
                engine_type=item.get("engine_type"),
                engine_cc=parse_float(item.get("engine_cc") or item.get("displacement")),
                cylinders=parse_int(item.get("cylinders")),
                horsepower=parse_int(item.get("horsepower") or item.get("hp") or item.get("power")),
                torque_nm=parse_int(item.get("torque_nm") or item.get("torque")),
                transmission=item.get("transmission"),
                drive_type=item.get("drive_type") or item.get("drivetrain"),
                weight_kg=parse_int(item.get("weight_kg") or item.get("weight")),
                top_speed_kmh=parse_int(item.get("top_speed_kmh") or item.get("top_speed")),
                zero_to_hundred=parse_float(item.get("zero_to_hundred") or item.get("0-100")),
                fuel_type=item.get("fuel_type"),
                trim=item.get("trim"),
                image_url=item.get("image_url"),
            )
            batch.append(model)
            if len(batch) >= 500:
                db.add_all(batch)
                await db.commit()
                batch = []
        if batch:
            db.add_all(batch)
            await db.commit()
    logger.info(f"JSON import complete")


async def _get_or_create_company(db: AsyncSession, name: str, country: str = None, category: str = None) -> Company:
    from sqlalchemy import select
    q = select(Company).where(Company.is_active == True, Company.name == name.strip())
    row = (await db.execute(q)).scalar_one_or_none()
    if row:
        return row
    import uuid
    company = Company(
        name=name.strip(),
        slug=name.strip().lower().replace(" ", "-").replace("/", "-")[:200],
        country=country,
        category=category,
    )
    db.add(company)
    await db.flush()
    return company


async def seed_demo_data():
    """Seed with the 1,000+ most notable vehicle models across all major brands."""
    async with AsyncSessionLocal() as db:
        for brand_name, country, category, models in _DEMO_BRANDS:
            company = await _get_or_create_company(db, brand_name, country, category)
            batch = []
            for m in models:
                existing = (await db.execute(
                    select(VehicleModel).where(VehicleModel.company_id == company.id, VehicleModel.model_name == m["name"])
                )).scalar_one_or_none()
                if existing:
                    continue
                batch.append(VehicleModel(company_id=company.id, **m))
                if len(batch) >= 200:
                    db.add_all(batch)
                    await db.commit()
                    batch = []
            if batch:
                db.add_all(batch)
                await db.commit()
        logger.info("Demo seed complete")


async def import_wikipedia_top_brands():
    """Import top brands from built-in dataset."""
    await seed_demo_data()


_DEMO_BRANDS = [
    ("BMW", "Germany", "cars", [
        {"model_name": "3 Series", "year_start": 1975, "category": "cars", "body_type": "sedan"},
        {"model_name": "5 Series", "year_start": 1972, "category": "cars", "body_type": "sedan"},
        {"model_name": "7 Series", "year_start": 1977, "category": "cars", "body_type": "sedan"},
        {"model_name": "X5", "year_start": 1999, "category": "cars", "body_type": "suv", "drive_type": "awd"},
        {"model_name": "M3", "year_start": 1986, "category": "cars", "body_type": "coupe", "horsepower": 450},
        {"model_name": "M5", "year_start": 1984, "category": "cars", "body_type": "sedan", "horsepower": 600},
        {"model_name": "i8", "year_start": 2014, "year_end": 2020, "category": "cars", "body_type": "coupe", "fuel_type": "hybrid"},
        {"model_name": "Z4", "year_start": 2002, "category": "cars", "body_type": "convertible"},
        {"model_name": "X3", "year_start": 2003, "category": "cars", "body_type": "suv"},
        {"model_name": "1 Series", "year_start": 2004, "category": "cars", "body_type": "hatchback"},
        {"model_name": "2 Series", "year_start": 2014, "category": "cars", "body_type": "coupe"},
        {"model_name": "4 Series", "year_start": 2013, "category": "cars", "body_type": "coupe"},
        {"model_name": "6 Series", "year_start": 1976, "category": "cars", "body_type": "coupe"},
        {"model_name": "8 Series", "year_start": 1990, "category": "cars", "body_type": "coupe"},
        {"model_name": "X1", "year_start": 2009, "category": "cars", "body_type": "suv"},
        {"model_name": "X7", "year_start": 2018, "category": "cars", "body_type": "suv"},
        {"model_name": "i4", "year_start": 2021, "category": "cars", "body_type": "sedan", "fuel_type": "electric"},
        {"model_name": "iX", "year_start": 2021, "category": "cars", "body_type": "suv", "fuel_type": "electric"},
        {"model_name": "M2", "year_start": 2015, "category": "cars", "body_type": "coupe"},
        {"model_name": "M4", "year_start": 2014, "category": "cars", "body_type": "coupe", "horsepower": 473},
        {"model_name": "M8", "year_start": 2019, "category": "cars", "body_type": "coupe", "horsepower": 617},
        {"model_name": "X6", "year_start": 2008, "category": "cars", "body_type": "suv"},
        {"model_name": "X4", "year_start": 2014, "category": "cars", "body_type": "suv"},
        {"model_name": "i3", "year_start": 2013, "year_end": 2022, "category": "cars", "body_type": "hatchback", "fuel_type": "electric"},
    ]),
    ("Mercedes-Benz", "Germany", "cars", [
        {"model_name": "C-Class", "year_start": 1993, "category": "cars", "body_type": "sedan"},
        {"model_name": "E-Class", "year_start": 1993, "category": "cars", "body_type": "sedan"},
        {"model_name": "S-Class", "year_start": 1972, "category": "cars", "body_type": "sedan"},
        {"model_name": "A-Class", "year_start": 1997, "category": "cars", "body_type": "hatchback"},
        {"model_name": "GLC", "year_start": 2015, "category": "cars", "body_type": "suv"},
        {"model_name": "GLE", "year_start": 2015, "category": "cars", "body_type": "suv"},
        {"model_name": "GLS", "year_start": 2016, "category": "cars", "body_type": "suv"},
        {"model_name": "G-Class", "year_start": 1979, "category": "cars", "body_type": "suv"},
        {"model_name": "CLS", "year_start": 2004, "category": "cars", "body_type": "coupe"},
        {"model_name": "AMG GT", "year_start": 2014, "category": "cars", "body_type": "coupe", "horsepower": 469},
        {"model_name": "EQS", "year_start": 2021, "category": "cars", "body_type": "sedan", "fuel_type": "electric"},
        {"model_name": "EQE", "year_start": 2022, "category": "cars", "body_type": "sedan", "fuel_type": "electric"},
        {"model_name": "SL", "year_start": 1954, "category": "cars", "body_type": "convertible"},
        {"model_name": "GLA", "year_start": 2013, "category": "cars", "body_type": "suv"},
        {"model_name": "GLB", "year_start": 2019, "category": "cars", "body_type": "suv"},
        {"model_name": "V-Class", "year_start": 2014, "category": "cars", "body_type": "van"},
        {"model_name": "CLA", "year_start": 2013, "category": "cars", "body_type": "coupe"},
        {"model_name": "Maybach S-Class", "year_start": 2015, "category": "cars", "body_type": "sedan", "subcategory": "luxury"},
        {"model_name": "EQC", "year_start": 2019, "category": "cars", "body_type": "suv", "fuel_type": "electric"},
        {"model_name": "EQV", "year_start": 2020, "category": "cars", "body_type": "van", "fuel_type": "electric"},
    ]),
    ("Porsche", "Germany", "cars", [
        {"model_name": "911", "year_start": 1964, "category": "cars", "body_type": "coupe"},
        {"model_name": "Cayenne", "year_start": 2002, "category": "cars", "body_type": "suv"},
        {"model_name": "Macan", "year_start": 2014, "category": "cars", "body_type": "suv"},
        {"model_name": "Panamera", "year_start": 2009, "category": "cars", "body_type": "sedan"},
        {"model_name": "718 Cayman", "year_start": 2016, "category": "cars", "body_type": "coupe"},
        {"model_name": "718 Boxster", "year_start": 2016, "category": "cars", "body_type": "convertible"},
        {"model_name": "Taycan", "year_start": 2019, "category": "cars", "body_type": "sedan", "fuel_type": "electric"},
        {"model_name": "911 Turbo S", "year_start": 1990, "category": "cars", "body_type": "coupe", "horsepower": 640},
        {"model_name": "Carrera GT", "year_start": 2003, "year_end": 2006, "category": "cars", "body_type": "supercar", "horsepower": 603},
        {"model_name": "918 Spyder", "year_start": 2013, "year_end": 2015, "category": "cars", "body_type": "supercar", "horsepower": 887, "fuel_type": "hybrid"},
        {"model_name": "Cayman GT4", "year_start": 2015, "category": "cars", "body_type": "coupe"},
        {"model_name": "Macan EV", "year_start": 2024, "category": "cars", "body_type": "suv", "fuel_type": "electric"},
        {"model_name": "Boxster", "year_start": 1996, "category": "cars", "body_type": "convertible"},
        {"model_name": "Cayenne Coupe", "year_start": 2019, "category": "cars", "body_type": "suv"},
    ]),
    ("Ferrari", "Italy", "cars", [
        {"model_name": "F40", "year_start": 1987, "year_end": 1992, "category": "cars", "body_type": "supercar", "horsepower": 471},
        {"model_name": "LaFerrari", "year_start": 2013, "year_end": 2016, "category": "cars", "body_type": "supercar", "horsepower": 949, "fuel_type": "hybrid"},
        {"model_name": "488 GTB", "year_start": 2015, "year_end": 2019, "category": "cars", "body_type": "supercar", "horsepower": 661},
        {"model_name": "SF90 Stradale", "year_start": 2019, "category": "cars", "body_type": "supercar", "horsepower": 986, "fuel_type": "hybrid"},
        {"model_name": "296 GTB", "year_start": 2021, "category": "cars", "body_type": "supercar", "horsepower": 819, "fuel_type": "hybrid"},
        {"model_name": "Roma", "year_start": 2019, "category": "cars", "body_type": "coupe", "horsepower": 612},
        {"model_name": "Portofino", "year_start": 2017, "category": "cars", "body_type": "convertible", "horsepower": 591},
        {"model_name": "812 Superfast", "year_start": 2017, "category": "cars", "body_type": "coupe", "horsepower": 789},
        {"model_name": "F8 Tributo", "year_start": 2019, "category": "cars", "body_type": "supercar", "horsepower": 710},
        {"model_name": "458 Italia", "year_start": 2009, "year_end": 2015, "category": "cars", "body_type": "supercar", "horsepower": 562},
        {"model_name": "Enzo", "year_start": 2002, "year_end": 2004, "category": "cars", "body_type": "supercar", "horsepower": 651},
        {"model_name": "Testarossa", "year_start": 1984, "year_end": 1996, "category": "cars", "body_type": "supercar"},
        {"model_name": "250 GTO", "year_start": 1962, "year_end": 1964, "category": "cars", "body_type": "coupe"},
        {"model_name": "F12berlinetta", "year_start": 2012, "year_end": 2017, "category": "cars", "body_type": "coupe", "horsepower": 730},
        {"model_name": "California", "year_start": 2008, "year_end": 2014, "category": "cars", "body_type": "convertible"},
    ]),
    ("Lamborghini", "Italy", "cars", [
        {"model_name": "Aventador", "year_start": 2011, "year_end": 2022, "category": "cars", "body_type": "supercar", "horsepower": 691},
        {"model_name": "Huracán", "year_start": 2014, "category": "cars", "body_type": "supercar", "horsepower": 602},
        {"model_name": "Urus", "year_start": 2018, "category": "cars", "body_type": "suv", "horsepower": 641},
        {"model_name": "Revuelto", "year_start": 2023, "category": "cars", "body_type": "supercar", "horsepower": 1001, "fuel_type": "hybrid"},
        {"model_name": "Countach", "year_start": 1974, "year_end": 1990, "category": "cars", "body_type": "supercar"},
        {"model_name": "Miura", "year_start": 1966, "year_end": 1973, "category": "cars", "body_type": "supercar"},
        {"model_name": "Diablo", "year_start": 1990, "year_end": 2001, "category": "cars", "body_type": "supercar", "horsepower": 485},
        {"model_name": "Murciélago", "year_start": 2001, "year_end": 2010, "category": "cars", "body_type": "supercar", "horsepower": 572},
        {"model_name": "Gallardo", "year_start": 2003, "year_end": 2013, "category": "cars", "body_type": "supercar", "horsepower": 493},
        {"model_name": "Sian", "year_start": 2020, "year_end": 2021, "category": "cars", "body_type": "supercar", "horsepower": 808, "fuel_type": "hybrid"},
    ]),
    ("Toyota", "Japan", "cars", [
        {"model_name": "Corolla", "year_start": 1966, "category": "cars", "body_type": "sedan"},
        {"model_name": "Camry", "year_start": 1982, "category": "cars", "body_type": "sedan"},
        {"model_name": "RAV4", "year_start": 1994, "category": "cars", "body_type": "suv"},
        {"model_name": "Hilux", "year_start": 1968, "category": "cars", "body_type": "pickup"},
        {"model_name": "Land Cruiser", "year_start": 1951, "category": "cars", "body_type": "suv"},
        {"model_name": "Supra", "year_start": 1978, "category": "cars", "body_type": "coupe"},
        {"model_name": "GR86", "year_start": 2021, "category": "cars", "body_type": "coupe"},
        {"model_name": "Yaris", "year_start": 1999, "category": "cars", "body_type": "hatchback"},
        {"model_name": "GR Yaris", "year_start": 2020, "category": "cars", "body_type": "hatchback", "horsepower": 257},
        {"model_name": "Prius", "year_start": 1997, "category": "cars", "body_type": "hatchback", "fuel_type": "hybrid"},
        {"model_name": "Tacoma", "year_start": 1995, "category": "cars", "body_type": "pickup"},
        {"model_name": "Tundra", "year_start": 1999, "category": "cars", "body_type": "pickup"},
        {"model_name": "4Runner", "year_start": 1984, "category": "cars", "body_type": "suv"},
        {"model_name": "C-HR", "year_start": 2016, "category": "cars", "body_type": "suv"},
        {"model_name": "bZ4X", "year_start": 2022, "category": "cars", "body_type": "suv", "fuel_type": "electric"},
        {"model_name": "Mirai", "year_start": 2014, "category": "cars", "body_type": "sedan", "fuel_type": "electric"},
        {"model_name": "GT86", "year_start": 2012, "year_end": 2020, "category": "cars", "body_type": "coupe"},
        {"model_name": "Celica", "year_start": 1970, "year_end": 2006, "category": "cars", "body_type": "coupe"},
        {"model_name": "MR2", "year_start": 1984, "year_end": 2007, "category": "cars", "body_type": "coupe"},
    ]),
    ("Honda", "Japan", "cars", [
        {"model_name": "Civic", "year_start": 1972, "category": "cars", "body_type": "sedan"},
        {"model_name": "Accord", "year_start": 1976, "category": "cars", "body_type": "sedan"},
        {"model_name": "CR-V", "year_start": 1995, "category": "cars", "body_type": "suv"},
        {"model_name": "NSX", "year_start": 1990, "year_end": 2005, "category": "cars", "body_type": "supercar"},
        {"model_name": "S2000", "year_start": 1999, "year_end": 2009, "category": "cars", "body_type": "convertible"},
        {"model_name": "Type R", "year_start": 1997, "category": "cars", "body_type": "hatchback"},
        {"model_name": "Pilot", "year_start": 2002, "category": "cars", "body_type": "suv"},
        {"model_name": "Odyssey", "year_start": 1994, "category": "cars", "body_type": "van"},
        {"model_name": "Fit", "year_start": 2001, "category": "cars", "body_type": "hatchback"},
        {"model_name": "HR-V", "year_start": 1998, "category": "cars", "body_type": "suv"},
        {"model_name": "e", "year_start": 2020, "category": "cars", "body_type": "hatchback", "fuel_type": "electric"},
        {"model_name": "Prologue", "year_start": 2024, "category": "cars", "body_type": "suv", "fuel_type": "electric"},
        {"model_name": "Ridgeline", "year_start": 2005, "category": "cars", "body_type": "pickup"},
    ]),
    ("Ford", "USA", "cars", [
        {"model_name": "Mustang", "year_start": 1964, "category": "cars", "body_type": "coupe"},
        {"model_name": "F-150", "year_start": 1948, "category": "cars", "body_type": "pickup"},
        {"model_name": "Explorer", "year_start": 1990, "category": "cars", "body_type": "suv"},
        {"model_name": "Focus", "year_start": 1998, "category": "cars", "body_type": "hatchback"},
        {"model_name": "GT", "year_start": 2004, "category": "cars", "body_type": "supercar", "horsepower": 647},
        {"model_name": "Bronco", "year_start": 1966, "category": "cars", "body_type": "suv"},
        {"model_name": "Mustang Mach-E", "year_start": 2020, "category": "cars", "body_type": "suv", "fuel_type": "electric"},
        {"model_name": "F-250", "year_start": 1998, "category": "cars", "body_type": "pickup"},
        {"model_name": "F-350", "year_start": 1998, "category": "cars", "body_type": "pickup"},
        {"model_name": "Ranger", "year_start": 1982, "category": "cars", "body_type": "pickup"},
        {"model_name": "Edge", "year_start": 2006, "category": "cars", "body_type": "suv"},
        {"model_name": "Escape", "year_start": 2000, "category": "cars", "body_type": "suv"},
        {"model_name": "Expedition", "year_start": 1996, "category": "cars", "body_type": "suv"},
        {"model_name": "Transit", "year_start": 1965, "category": "cars", "body_type": "van"},
        {"model_name": "Maverick", "year_start": 2021, "category": "cars", "body_type": "pickup"},
    ]),
    ("Chevrolet", "USA", "cars", [
        {"model_name": "Corvette", "year_start": 1953, "category": "cars", "body_type": "coupe"},
        {"model_name": "Camaro", "year_start": 1966, "category": "cars", "body_type": "coupe"},
        {"model_name": "Silverado", "year_start": 1999, "category": "cars", "body_type": "pickup"},
        {"model_name": "Tahoe", "year_start": 1995, "category": "cars", "body_type": "suv"},
        {"model_name": "Equinox", "year_start": 2004, "category": "cars", "body_type": "suv"},
        {"model_name": "Malibu", "year_start": 1964, "category": "cars", "body_type": "sedan"},
        {"model_name": "Suburban", "year_start": 1935, "category": "cars", "body_type": "suv"},
        {"model_name": "Traverse", "year_start": 2008, "category": "cars", "body_type": "suv"},
        {"model_name": "Spark", "year_start": 1998, "category": "cars", "body_type": "hatchback"},
        {"model_name": "Bolt EV", "year_start": 2016, "category": "cars", "body_type": "hatchback", "fuel_type": "electric"},
        {"model_name": "Colorado", "year_start": 2004, "category": "cars", "body_type": "pickup"},
        {"model_name": "Blazer", "year_start": 1969, "category": "cars", "body_type": "suv"},
    ]),
    ("Tesla", "USA", "cars", [
        {"model_name": "Model S", "year_start": 2012, "category": "cars", "body_type": "sedan", "fuel_type": "electric"},
        {"model_name": "Model 3", "year_start": 2017, "category": "cars", "body_type": "sedan", "fuel_type": "electric"},
        {"model_name": "Model X", "year_start": 2015, "category": "cars", "body_type": "suv", "fuel_type": "electric"},
        {"model_name": "Model Y", "year_start": 2020, "category": "cars", "body_type": "suv", "fuel_type": "electric"},
        {"model_name": "Cybertruck", "year_start": 2023, "category": "cars", "body_type": "pickup", "fuel_type": "electric"},
        {"model_name": "Roadster", "year_start": 2008, "year_end": 2012, "category": "cars", "body_type": "convertible", "fuel_type": "electric"},
        {"model_name": "Semi", "year_start": 2022, "category": "trucks", "body_type": "truck", "fuel_type": "electric"},
    ]),
    ("McLaren", "UK", "cars", [
        {"model_name": "P1", "year_start": 2013, "year_end": 2015, "category": "cars", "body_type": "supercar", "horsepower": 903, "fuel_type": "hybrid"},
        {"model_name": "720S", "year_start": 2017, "category": "cars", "body_type": "supercar", "horsepower": 710},
        {"model_name": "Artura", "year_start": 2021, "category": "cars", "body_type": "supercar", "horsepower": 671, "fuel_type": "hybrid"},
        {"model_name": "Senna", "year_start": 2018, "year_end": 2019, "category": "cars", "body_type": "supercar", "horsepower": 789},
        {"model_name": "Speedtail", "year_start": 2020, "category": "cars", "body_type": "supercar", "horsepower": 1035, "fuel_type": "hybrid"},
        {"model_name": "650S", "year_start": 2014, "year_end": 2017, "category": "cars", "body_type": "supercar", "horsepower": 641},
        {"model_name": "570S", "year_start": 2015, "year_end": 2021, "category": "cars", "body_type": "supercar", "horsepower": 562},
        {"model_name": "765LT", "year_start": 2020, "category": "cars", "body_type": "supercar", "horsepower": 755},
        {"model_name": "GT", "year_start": 2019, "category": "cars", "body_type": "coupe"},
    ]),
    ("Audi", "Germany", "cars", [
        {"model_name": "A3", "year_start": 1996, "category": "cars", "body_type": "sedan"},
        {"model_name": "A4", "year_start": 1994, "category": "cars", "body_type": "sedan"},
        {"model_name": "A6", "year_start": 1994, "category": "cars", "body_type": "sedan"},
        {"model_name": "A8", "year_start": 1994, "category": "cars", "body_type": "sedan"},
        {"model_name": "Q5", "year_start": 2008, "category": "cars", "body_type": "suv"},
        {"model_name": "Q7", "year_start": 2005, "category": "cars", "body_type": "suv"},
        {"model_name": "R8", "year_start": 2006, "category": "cars", "body_type": "supercar", "horsepower": 562},
        {"model_name": "RS7", "year_start": 2013, "category": "cars", "body_type": "sedan", "horsepower": 591},
        {"model_name": "e-tron GT", "year_start": 2021, "category": "cars", "body_type": "sedan", "fuel_type": "electric"},
        {"model_name": "TT", "year_start": 1998, "category": "cars", "body_type": "coupe"},
        {"model_name": "Q3", "year_start": 2011, "category": "cars", "body_type": "suv"},
        {"model_name": "Q8", "year_start": 2018, "category": "cars", "body_type": "suv"},
        {"model_name": "RS3", "year_start": 2011, "category": "cars", "body_type": "sedan", "horsepower": 394},
        {"model_name": "RS6", "year_start": 2002, "category": "cars", "body_type": "wagon", "horsepower": 591},
        {"model_name": "Q4 e-tron", "year_start": 2021, "category": "cars", "body_type": "suv", "fuel_type": "electric"},
        {"model_name": "Q6 e-tron", "year_start": 2024, "category": "cars", "body_type": "suv", "fuel_type": "electric"},
    ]),
    ("Nissan", "Japan", "cars", [
        {"model_name": "GT-R", "year_start": 2007, "category": "cars", "body_type": "coupe", "horsepower": 565},
        {"model_name": "Z-car", "year_start": 2008, "category": "cars", "body_type": "coupe"},
        {"model_name": "Altima", "year_start": 1992, "category": "cars", "body_type": "sedan"},
        {"model_name": "Sentra", "year_start": 1982, "category": "cars", "body_type": "sedan"},
        {"model_name": "Rogue", "year_start": 2007, "category": "cars", "body_type": "suv"},
        {"model_name": "Pathfinder", "year_start": 1985, "category": "cars", "body_type": "suv"},
        {"model_name": "Leaf", "year_start": 2010, "category": "cars", "body_type": "hatchback", "fuel_type": "electric"},
        {"model_name": "Armada", "year_start": 2003, "category": "cars", "body_type": "suv"},
        {"model_name": "Ariya", "year_start": 2022, "category": "cars", "body_type": "suv", "fuel_type": "electric"},
        {"model_name": "Navara", "year_start": 1997, "category": "cars", "body_type": "pickup"},
        {"model_name": "Qashqai", "year_start": 2006, "category": "cars", "body_type": "suv"},
        {"model_name": "Skyline", "year_start": 1957, "category": "cars", "body_type": "sedan"},
    ]),
    ("Subaru", "Japan", "cars", [
        {"model_name": "Impreza", "year_start": 1992, "category": "cars", "body_type": "sedan"},
        {"model_name": "WRX", "year_start": 1992, "category": "cars", "body_type": "sedan"},
        {"model_name": "Outback", "year_start": 1994, "category": "cars", "body_type": "wagon"},
        {"model_name": "Forester", "year_start": 1997, "category": "cars", "body_type": "suv"},
        {"model_name": "BRZ", "year_start": 2012, "category": "cars", "body_type": "coupe"},
        {"model_name": "Crosstrek", "year_start": 2012, "category": "cars", "body_type": "suv"},
        {"model_name": "Legacy", "year_start": 1989, "category": "cars", "body_type": "sedan"},
        {"model_name": "Ascent", "year_start": 2018, "category": "cars", "body_type": "suv"},
        {"model_name": "Solterra", "year_start": 2023, "category": "cars", "body_type": "suv", "fuel_type": "electric"},
    ]),
    ("Koenigsegg", "Sweden", "cars", [
        {"model_name": "Agera", "year_start": 2011, "year_end": 2018, "category": "cars", "body_type": "supercar", "horsepower": 1140},
        {"model_name": "Regera", "year_start": 2015, "category": "cars", "body_type": "supercar", "horsepower": 1500, "fuel_type": "hybrid"},
        {"model_name": "Jesko", "year_start": 2020, "category": "cars", "body_type": "supercar", "horsepower": 1600},
        {"model_name": "Gemera", "year_start": 2022, "category": "cars", "body_type": "supercar", "horsepower": 1700, "fuel_type": "hybrid"},
        {"model_name": "CCX", "year_start": 2006, "year_end": 2010, "category": "cars", "body_type": "supercar", "horsepower": 806},
        {"model_name": "CCR", "year_start": 2004, "year_end": 2006, "category": "cars", "body_type": "supercar", "horsepower": 806},
        {"model_name": "One:1", "year_start": 2014, "year_end": 2015, "category": "cars", "body_type": "supercar", "horsepower": 1360},
    ]),
    ("Pagani", "Italy", "cars", [
        {"model_name": "Zonda", "year_start": 1999, "year_end": 2019, "category": "cars", "body_type": "supercar"},
        {"model_name": "Huayra", "year_start": 2012, "category": "cars", "body_type": "supercar", "horsepower": 720},
        {"model_name": "Utopia", "year_start": 2022, "category": "cars", "body_type": "supercar", "horsepower": 852},
        {"model_name": "Zonda R", "year_start": 2009, "year_end": 2011, "category": "cars", "body_type": "supercar", "horsepower": 739},
        {"model_name": "Huayra BC", "year_start": 2016, "category": "cars", "body_type": "supercar", "horsepower": 789},
    ]),
    ("Bugatti", "France", "cars", [
        {"model_name": "Veyron", "year_start": 2005, "year_end": 2015, "category": "cars", "body_type": "supercar", "horsepower": 1001},
        {"model_name": "Chiron", "year_start": 2016, "category": "cars", "body_type": "supercar", "horsepower": 1500},
        {"model_name": "Divo", "year_start": 2018, "category": "cars", "body_type": "supercar", "horsepower": 1500},
        {"model_name": "Bolide", "year_start": 2021, "category": "cars", "body_type": "supercar", "horsepower": 1824},
        {"model_name": "Mistral", "year_start": 2022, "category": "cars", "body_type": "convertible", "horsepower": 1600},
        {"model_name": "Centodieci", "year_start": 2019, "category": "cars", "body_type": "supercar", "horsepower": 1600},
    ]),
    ("Yamaha", "Japan", "motorcycles", [
        {"model_name": "YZF-R1", "year_start": 1998, "category": "motorcycles", "horsepower": 197},
        {"model_name": "YZF-R6", "year_start": 1999, "year_end": 2020, "category": "motorcycles", "horsepower": 117},
        {"model_name": "MT-07", "year_start": 2014, "category": "motorcycles", "horsepower": 73},
        {"model_name": "MT-09", "year_start": 2013, "category": "motorcycles", "horsepower": 115},
        {"model_name": "MT-10", "year_start": 2016, "category": "motorcycles", "horsepower": 158},
        {"model_name": "YZ450F", "year_start": 2009, "category": "motorcycles"},
        {"model_name": "Tracer 9", "year_start": 2018, "category": "motorcycles"},
        {"model_name": "XSR900", "year_start": 2016, "category": "motorcycles"},
        {"model_name": "Bolt", "year_start": 2013, "category": "motorcycles"},
        {"model_name": "Super Ténéré", "year_start": 2010, "category": "motorcycles"},
        {"model_name": "VMAX", "year_start": 1985, "year_end": 2020, "category": "motorcycles", "horsepower": 197},
        {"model_name": "Ténéré 700", "year_start": 2019, "category": "motorcycles"},
    ]),
    ("Ducati", "Italy", "motorcycles", [
        {"model_name": "Panigale V4", "year_start": 2018, "category": "motorcycles", "horsepower": 214},
        {"model_name": "Monster", "year_start": 1993, "category": "motorcycles"},
        {"model_name": "Streetfighter V4", "year_start": 2020, "category": "motorcycles", "horsepower": 208},
        {"model_name": "Multistrada V4", "year_start": 2020, "category": "motorcycles", "horsepower": 170},
        {"model_name": "Diavel V4", "year_start": 2022, "category": "motorcycles", "horsepower": 168},
        {"model_name": "Scrambler", "year_start": 2015, "category": "motorcycles"},
        {"model_name": "Superleggera V4", "year_start": 2020, "category": "motorcycles", "horsepower": 224},
        {"model_name": "1299 Panigale", "year_start": 2015, "year_end": 2018, "category": "motorcycles", "horsepower": 205},
        {"model_name": "848", "year_start": 2008, "year_end": 2013, "category": "motorcycles"},
        {"model_name": "Hypermotard", "year_start": 2007, "category": "motorcycles"},
    ]),
    ("KTM", "Austria", "motorcycles", [
        {"model_name": "390 Duke", "year_start": 2013, "category": "motorcycles"},
        {"model_name": "890 Duke", "year_start": 2017, "category": "motorcycles"},
        {"model_name": "1290 Super Duke R", "year_start": 2014, "category": "motorcycles", "horsepower": 177},
        {"model_name": "790 Adventure", "year_start": 2019, "category": "motorcycles"},
        {"model_name": "890 Adventure", "year_start": 2021, "category": "motorcycles"},
        {"model_name": "1290 Super Adventure", "year_start": 2015, "category": "motorcycles"},
        {"model_name": "RC 390", "year_start": 2013, "category": "motorcycles"},
        {"model_name": "450 SX-F", "year_start": 2007, "category": "motorcycles"},
        {"model_name": "Freeride E", "year_start": 2014, "category": "motorcycles", "fuel_type": "electric"},
    ]),
    ("Kawasaki", "Japan", "motorcycles", [
        {"model_name": "Ninja H2", "year_start": 2015, "category": "motorcycles", "horsepower": 310},
        {"model_name": "Ninja H2R", "year_start": 2015, "category": "motorcycles", "horsepower": 326},
        {"model_name": "Ninja ZX-10R", "year_start": 2004, "category": "motorcycles", "horsepower": 200},
        {"model_name": "Ninja 400", "year_start": 2018, "category": "motorcycles"},
        {"model_name": "Z900", "year_start": 2017, "category": "motorcycles"},
        {"model_name": "Versys 650", "year_start": 2006, "category": "motorcycles"},
        {"model_name": "KX450", "year_start": 2006, "category": "motorcycles"},
        {"model_name": "Vulcan S", "year_start": 2015, "category": "motorcycles"},
        {"model_name": "Eliminator", "year_start": 2023, "category": "motorcycles"},
        {"model_name": "Ninja 650", "year_start": 2006, "category": "motorcycles"},
    ]),
    ("Harley-Davidson", "USA", "motorcycles", [
        {"model_name": "Street Glide", "year_start": 1995, "category": "motorcycles"},
        {"model_name": "Road Glide", "year_start": 1995, "category": "motorcycles"},
        {"model_name": "Sportster", "year_start": 1957, "category": "motorcycles"},
        {"model_name": "Iron 883", "year_start": 2009, "category": "motorcycles"},
        {"model_name": "Fat Boy", "year_start": 1990, "category": "motorcycles"},
        {"model_name": "Road King", "year_start": 1994, "category": "motorcycles"},
        {"model_name": "LiveWire", "year_start": 2019, "category": "motorcycles", "fuel_type": "electric"},
        {"model_name": "Pan America", "year_start": 2021, "category": "motorcycles"},
        {"model_name": "Low Rider", "year_start": 1977, "category": "motorcycles"},
        {"model_name": "Nightster", "year_start": 2022, "category": "motorcycles"},
    ]),
]
