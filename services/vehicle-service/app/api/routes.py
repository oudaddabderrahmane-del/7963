import uuid
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query

from app.services.comparison_service import ComparisonService
from app.services.garage_service import GarageService
from app.services.importer_service import ImporterService
from app.services.ranking_service import RankingService
from app.services.telemetry_service import TelemetryService
from app.services.track_service import TrackService
from app.services.vehicle_service import VehicleService

router = APIRouter(prefix="/api/v1")


async def get_db():
    from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
    from app.config import settings
    engine = create_async_engine(settings.DATABASE_URL, echo=False)
    async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with async_session() as session:
        yield session


def vehicle_service(db=Depends(get_db)):
    return VehicleService(db)


def track_service(db=Depends(get_db)):
    return TrackService(db)


def telemetry_service(db=Depends(get_db)):
    return TelemetryService(db)


def ranking_service(db=Depends(get_db)):
    return RankingService(db)


def comparison_service(db=Depends(get_db)):
    return ComparisonService(db)


def garage_service(db=Depends(get_db)):
    return GarageService(db)


def importer_service(db=Depends(get_db)):
    return ImporterService(db)


# --- Vehicle endpoints ---

@router.get("/vehicles")
async def search_vehicles(
    query: Optional[str] = Query(None),
    vehicle_type: Optional[str] = Query(None, alias="type"),
    category: Optional[str] = Query(None),
    manufacturer: Optional[uuid.UUID] = Query(None),
    min_year: Optional[int] = Query(None),
    max_year: Optional[int] = Query(None),
    min_price: Optional[float] = Query(None),
    max_price: Optional[float] = Query(None),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    service: VehicleService = Depends(vehicle_service),
):
    vehicles = await service.search_vehicles(
        query=query, vehicle_type=vehicle_type, category=category,
        manufacturer_id=manufacturer, min_year=min_year, max_year=max_year,
        min_price=min_price, max_price=max_price, limit=limit, offset=offset,
    )
    return {"vehicles": vehicles, "limit": limit, "offset": offset}


@router.get("/vehicles/{slug}")
async def get_vehicle(
    slug: str,
    service: VehicleService = Depends(vehicle_service),
):
    vehicle = await service.get_vehicle(slug)
    if not vehicle:
        raise HTTPException(404, "Vehicle not found")
    return vehicle


@router.get("/vehicles/{id}/similar")
async def get_similar_vehicles(
    id: uuid.UUID,
    limit: int = Query(6, ge=1, le=20),
    service: VehicleService = Depends(vehicle_service),
):
    vehicles = await service.get_similar_vehicles(id, limit)
    return {"vehicles": vehicles}


@router.post("/vehicles/compare")
async def compare_vehicles(
    vehicle_ids: List[uuid.UUID],
    service: ComparisonService = Depends(comparison_service),
):
    comparison = await service.compare_vehicles(vehicle_ids)
    return {"comparison": comparison}


@router.get("/vehicles/featured")
async def get_featured(
    limit: int = Query(8, ge=1, le=50),
    service: VehicleService = Depends(vehicle_service),
):
    vehicles = await service.get_featured_vehicles(limit)
    return {"vehicles": vehicles}


# --- Manufacturer endpoints ---

@router.get("/manufacturers")
async def get_manufacturers(
    db=Depends(get_db),
):
    from app.models.vehicle import Manufacturer
    from sqlalchemy import select
    result = await db.execute(select(Manufacturer).order_by(Manufacturer.name))
    mfrs = result.scalars().all()
    return {
        "manufacturers": [
            {
                "id": str(m.id), "name": m.name, "slug": m.slug,
                "logo_url": m.logo_url, "country": m.country,
                "is_verified": m.is_verified,
            }
            for m in mfrs
        ]
    }


@router.get("/manufacturers/{slug}")
async def get_manufacturer(
    slug: str,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db=Depends(get_db),
    service: VehicleService = Depends(vehicle_service),
):
    from app.models.vehicle import Manufacturer
    from sqlalchemy import select
    result = await db.execute(select(Manufacturer).where(Manufacturer.slug == slug))
    mfr = result.scalar_one_or_none()
    if not mfr:
        raise HTTPException(404, "Manufacturer not found")
    vehicles = await service.get_vehicles_by_manufacturer(mfr.id, limit, offset)
    return {
        "id": str(mfr.id), "name": mfr.name, "slug": mfr.slug,
        "logo_url": mfr.logo_url, "country": mfr.country,
        "founded_year": mfr.founded_year, "description": mfr.description,
        "is_verified": mfr.is_verified,
        "vehicles": vehicles,
    }


@router.get("/manufacturers/{id}/rankings")
async def get_manufacturer_rankings(
    id: uuid.UUID,
    service: RankingService = Depends(ranking_service),
):
    rankings = await service.get_manufacturer_rankings(id)
    return rankings


# --- Track endpoints ---

@router.get("/tracks")
async def search_tracks(
    query: Optional[str] = Query(None),
    track_type: Optional[str] = Query(None, alias="type"),
    country: Optional[str] = Query(None),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    service: TrackService = Depends(track_service),
):
    tracks = await service.search_tracks(query, track_type, country, limit, offset)
    return {"tracks": tracks, "limit": limit, "offset": offset}


@router.get("/tracks/{slug}")
async def get_track(
    slug: str,
    service: TrackService = Depends(track_service),
):
    track = await service.get_track(slug)
    if not track:
        raise HTTPException(404, "Track not found")
    records = await service.get_track_records(slug)
    return {**track, "records": records}


@router.get("/tracks/{slug}/rankings")
async def get_track_rankings(
    slug: str,
    vehicle_type: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=200),
    service: TrackService = Depends(track_service),
):
    rankings = await service.get_rankings(slug, vehicle_type, limit)
    return {"rankings": rankings}


@router.get("/tracks/nearby")
async def get_nearby_tracks(
    lat: float = Query(...),
    lng: float = Query(...),
    radius: float = Query(100),
    service: TrackService = Depends(track_service),
):
    tracks = await service.get_nearby_tracks(lat, lng, radius)
    return {"tracks": tracks}


@router.get("/tracks/nurburgring/rankings")
async def get_nurburgring_rankings(
    limit: int = Query(50, ge=1, le=200),
    service: TrackService = Depends(track_service),
):
    rankings = await service.get_nurburgring_rankings(limit)
    return {"rankings": rankings}


@router.get("/tracks/rankings/global")
async def get_global_rankings(
    limit: int = Query(100, ge=1, le=500),
    db=Depends(get_db),
):
    svc = RankingService(db)
    rankings = await svc.get_global_rankings(uuid.uuid4(), limit)
    return {"rankings": rankings}


# --- Telemetry endpoints ---

@router.post("/telemetry")
async def create_telemetry_session(
    data: dict,
    service: TelemetryService = Depends(telemetry_service),
):
    session = await service.create_session(data)
    return {"id": str(session.id)}


@router.get("/telemetry/{id}")
async def get_telemetry_session(
    id: uuid.UUID,
    service: TelemetryService = Depends(telemetry_service),
):
    session = await service.get_session(id)
    if not session:
        raise HTTPException(404, "Session not found")
    return session


@router.get("/telemetry/user/{user_id}")
async def get_user_telemetry(
    user_id: uuid.UUID,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    service: TelemetryService = Depends(telemetry_service),
):
    sessions = await service.get_user_sessions(user_id, limit, offset)
    return {"sessions": sessions, "limit": limit, "offset": offset}


@router.post("/telemetry/compare")
async def compare_telemetry(
    session_ids: List[uuid.UUID],
    service: TelemetryService = Depends(telemetry_service),
):
    sessions = await service.compare_sessions(session_ids)
    return {"sessions": sessions}


@router.get("/telemetry/analyze/{id}")
async def analyze_telemetry(
    id: uuid.UUID,
    service: TelemetryService = Depends(telemetry_service),
):
    try:
        analysis = await service.analyze_performance(id)
        return analysis
    except ValueError as e:
        raise HTTPException(404, str(e))


# --- Lap Time endpoints ---

@router.post("/lap-times")
async def submit_lap_time(
    data: dict,
    service: RankingService = Depends(ranking_service),
):
    lap = await service.update_ranking(
        vehicle_id=data["vehicle_id"],
        track_id=data["track_id"],
        time_seconds=data["time_seconds"],
        user_id=data["user_id"],
    )
    return {"id": str(lap.id)}


@router.get("/lap-times/{id}")
async def get_lap_time(
    id: uuid.UUID,
    db=Depends(get_db),
):
    from app.models.vehicle import LapTime
    lap = await db.get(LapTime, id)
    if not lap:
        raise HTTPException(404, "Lap time not found")
    return {
        "id": str(lap.id), "vehicle_id": str(lap.vehicle_id),
        "track_id": str(lap.track_id), "user_id": str(lap.user_id),
        "time_seconds": lap.time_seconds, "conditions": lap.conditions,
        "is_verified": lap.is_verified,
        "date": lap.date.isoformat() if lap.date else None,
    }


# --- Garage / Collection endpoints ---

@router.post("/garages")
async def create_garage(
    user_id: uuid.UUID = Query(...),
    name: str = Query(...),
    description: Optional[str] = Query(None),
    is_public: bool = Query(True),
    service: GarageService = Depends(garage_service),
):
    collection = await service.create_collection(user_id, name, description, is_public)
    return {"id": str(collection.id), "name": collection.name}


@router.get("/garages/{id}")
async def get_garage(
    id: uuid.UUID,
    service: GarageService = Depends(garage_service),
):
    collection = await service.get_collection(id)
    if not collection:
        raise HTTPException(404, "Collection not found")
    return collection


@router.post("/garages/{id}/vehicles")
async def add_vehicle_to_garage(
    id: uuid.UUID,
    vehicle_id: uuid.UUID = Query(...),
    service: GarageService = Depends(garage_service),
):
    try:
        result = await service.add_vehicle(id, vehicle_id)
        return result
    except ValueError as e:
        raise HTTPException(404, str(e))


@router.delete("/garages/{id}/vehicles/{vehicle_id}")
async def remove_vehicle_from_garage(
    id: uuid.UUID,
    vehicle_id: uuid.UUID,
    service: GarageService = Depends(garage_service),
):
    try:
        result = await service.remove_vehicle(id, vehicle_id)
        return result
    except ValueError as e:
        raise HTTPException(404, str(e))


@router.get("/garages/user/{user_id}")
async def get_user_garages(
    user_id: uuid.UUID,
    service: GarageService = Depends(garage_service),
):
    collections = await service.get_user_collections(user_id)
    return {"collections": collections}


@router.get("/garages/featured")
async def get_featured_garages(
    limit: int = Query(8, ge=1, le=50),
    service: GarageService = Depends(garage_service),
):
    collections = await service.get_featured_collections(limit)
    return {"collections": collections}


# --- Build Setup endpoints ---

@router.post("/setups")
async def create_setup(
    data: dict,
    db=Depends(get_db),
):
    from app.models.vehicle import BuildSetup
    setup = BuildSetup(**data)
    db.add(setup)
    await db.commit()
    await db.refresh(setup)
    return {"id": str(setup.id)}


@router.get("/setups/{id}")
async def get_setup(
    id: uuid.UUID,
    db=Depends(get_db),
):
    from app.models.vehicle import BuildSetup
    setup = await db.get(BuildSetup, id)
    if not setup:
        raise HTTPException(404, "Setup not found")
    return {
        "id": str(setup.id), "user_id": str(setup.user_id),
        "vehicle_id": str(setup.vehicle_id), "name": setup.name,
        "description": setup.description, "category": setup.category,
        "parts": setup.parts, "total_cost": setup.total_cost,
        "horsepower_gain": setup.horsepower_gain,
        "image_url": setup.image_url, "is_public": setup.is_public,
        "like_count": setup.like_count,
    }


@router.get("/setups/vehicle/{vehicle_id}")
async def get_vehicle_setups(
    vehicle_id: uuid.UUID,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db=Depends(get_db),
):
    from app.models.vehicle import BuildSetup
    from sqlalchemy import select
    result = await db.execute(
        select(BuildSetup)
        .where(BuildSetup.vehicle_id == vehicle_id, BuildSetup.is_public == True)
        .order_by(BuildSetup.created_at.desc())
        .offset(offset).limit(limit)
    )
    setups = result.scalars().all()
    return {
        "setups": [
            {
                "id": str(s.id), "name": s.name, "category": s.category,
                "total_cost": s.total_cost, "horsepower_gain": s.horsepower_gain,
                "like_count": s.like_count,
            }
            for s in setups
        ]
    }


@router.get("/setups/top/{vehicle_id}")
async def get_top_setups(
    vehicle_id: uuid.UUID,
    limit: int = Query(10, ge=1, le=50),
    db=Depends(get_db),
):
    from app.models.vehicle import BuildSetup
    from sqlalchemy import select
    result = await db.execute(
        select(BuildSetup)
        .where(BuildSetup.vehicle_id == vehicle_id, BuildSetup.is_public == True)
        .order_by(BuildSetup.like_count.desc())
        .limit(limit)
    )
    setups = result.scalars().all()
    return {
        "setups": [
            {
                "id": str(s.id), "name": s.name, "category": s.category,
                "total_cost": s.total_cost, "horsepower_gain": s.horsepower_gain,
                "like_count": s.like_count,
            }
            for s in setups
        ]
    }


# --- Seed endpoints ---

@router.post("/seed/import")
async def trigger_seed_import(
    service: ImporterService = Depends(importer_service),
):
    mfr = await service.import_manufacturers()
    veh = await service.import_vehicles()
    trk = await service.import_tracks()
    return {"manufacturers_imported": mfr, "vehicles_imported": veh, "tracks_imported": trk}


@router.get("/seed/status")
async def get_seed_status(
    service: ImporterService = Depends(importer_service),
):
    status = await service.check_seed_status()
    return status
