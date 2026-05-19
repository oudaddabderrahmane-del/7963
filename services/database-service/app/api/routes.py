import math
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from common_pkg.database.session import get_db
from common_pkg.models.vehicles import Company, VehicleModel, Track
from app.services.database_service import DatabaseService, ModelFilter, CompanyFilter
from app.services.search import SearchService
from app.services.import_engine import import_engine
from app.services.search_indexer import search_indexer
from app.services.cache_service import cache_service
from app.api.admin import admin_router

router = APIRouter()
router.include_router(admin_router)


def get_db_service(db: AsyncSession = Depends(get_db)) -> DatabaseService:
    return DatabaseService(db)


def get_search_service() -> SearchService:
    return SearchService()


# ─── Companies ───────────────────────────────────────────────────────


@router.get("/companies")
async def list_companies(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: Optional[str] = None,
    country: Optional[str] = None,
    category: Optional[str] = None,
    verified: Optional[bool] = None,
    sort_by: str = "name",
    svc: DatabaseService = Depends(get_db_service),
):
    filters = CompanyFilter(search=search, country=country, category=category, verified=verified)
    items, total = await svc.list_companies(filters=filters, page=page, page_size=page_size, sort_by=sort_by)
    return {
        "success": True,
        "data": items,
        "total": total,
        "page": page,
        "pages": math.ceil(total / page_size),
    }


@router.get("/companies/{company_id}")
async def get_company(company_id: str, svc: DatabaseService = Depends(get_db_service)):
    company = await svc.get_company(company_id)
    if not company:
        raise HTTPException(404, "Company not found")
    models = await svc.list_models(ModelFilter(company_id=company_id))
    return {"success": True, "data": {**company, "models": models}}


# ─── Vehicle Models ──────────────────────────────────────────────────


@router.get("/models")
async def list_models(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: Optional[str] = None,
    company_id: Optional[str] = None,
    category: Optional[str] = None,
    year_start: Optional[int] = None,
    year_end: Optional[int] = None,
    hp_min: Optional[int] = None,
    hp_max: Optional[int] = None,
    body_type: Optional[str] = None,
    engine_type: Optional[str] = None,
    fuel_type: Optional[str] = None,
    transmission: Optional[str] = None,
    drive_type: Optional[str] = None,
    sort_by: str = "model_name",
    svc: DatabaseService = Depends(get_db_service),
):
    filters = ModelFilter(
        search=search, company_id=company_id, category=category,
        year_start=year_start, year_end=year_end,
        hp_min=hp_min, hp_max=hp_max,
        body_type=body_type, engine_type=engine_type,
        fuel_type=fuel_type, transmission=transmission, drive_type=drive_type,
    )
    items, total = await svc.list_models(filters=filters, page=page, page_size=page_size, sort_by=sort_by)
    return {
        "success": True,
        "data": items,
        "total": total,
        "page": page,
        "pages": math.ceil(total / page_size),
    }


@router.get("/models/{model_id}")
async def get_model(model_id: str, svc: DatabaseService = Depends(get_db_service)):
    model = await svc.get_model(model_id)
    if not model:
        raise HTTPException(404, "Model not found")
    company = None
    if model.get("company_id"):
        company = await svc.get_company(model["company_id"])
    return {"success": True, "data": {**model, "company": company}}


# ─── Tracks ──────────────────────────────────────────────────────────


@router.get("/tracks")
async def list_tracks(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: Optional[str] = None,
    country: Optional[str] = None,
    track_type: Optional[str] = None,
    sort_by: str = "name",
    svc: DatabaseService = Depends(get_db_service),
):
    items, total = await svc.list_tracks(
        search=search, country=country, track_type=track_type,
        page=page, page_size=page_size, sort_by=sort_by,
    )
    return {
        "success": True,
        "data": items,
        "total": total,
        "page": page,
        "pages": math.ceil(total / page_size),
    }


@router.get("/tracks/{track_id}")
async def get_track(track_id: str, svc: DatabaseService = Depends(get_db_service)):
    track = await svc.get_track(track_id)
    if not track:
        raise HTTPException(404, "Track not found")
    return {"success": True, "data": track}


# ─── Global Search ───────────────────────────────────────────────────


@router.get("/search")
async def global_search(
    q: str = Query(..., min_length=1),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=50),
    svc: DatabaseService = Depends(get_db_service),
):
    es_results = await search_indexer.search(q, page=page, page_size=page_size)
    if es_results:
        return {"success": True, "data": es_results, "source": "elasticsearch"}

    companies, co_total = await svc.list_companies(
        filters=CompanyFilter(search=q), page=page, page_size=page_size,
    )
    models, md_total = await svc.list_models(
        filters=ModelFilter(search=q), page=page, page_size=page_size,
    )
    tracks, tr_total = await svc.list_tracks(search=q, page=page, page_size=page_size)

    return {
        "success": True,
        "data": {
            "companies": {"items": companies, "total": co_total},
            "models": {"items": models, "total": md_total},
            "tracks": {"items": tracks, "total": tr_total},
        },
        "source": "database",
    }


@router.get("/search/autocomplete")
async def autocomplete(q: str = Query(..., min_length=1), svc: DatabaseService = Depends(get_db_service)):
    cached = await cache_service.get(f"autocomplete:{q}")
    if cached:
        return {"success": True, "data": cached, "source": "cache"}

    es_results = await search_indexer.autocomplete(q)
    if es_results:
        await cache_service.set(f"autocomplete:{q}", es_results, ttl=60)
        return {"success": True, "data": es_results, "source": "elasticsearch"}

    results = await svc.autocomplete(q)
    await cache_service.set(f"autocomplete:{q}", results, ttl=60)
    return {"success": True, "data": results, "source": "database"}


# ─── Database Stats ──────────────────────────────────────────────────


@router.get("/database/stats")
async def database_stats():
    cached = await cache_service.get("database:stats")
    if cached:
        return {"success": True, "data": cached, "source": "cache"}
    stats = await import_engine.get_stats()
    await cache_service.set("database:stats", stats, ttl=120)
    return {"success": True, "data": stats, "source": "live"}


# ─── Import Endpoints ────────────────────────────────────────────────


@router.post("/database/import")
async def trigger_import(
    source: str = Query(..., description="Import source"),
    importer_type: str = Query("auto", description="Importer type override"),
):
    job = await import_engine.run_import(source=source, importer_type=importer_type)
    return {"success": True, "data": job.to_dict()}


@router.post("/database/reindex")
async def trigger_reindex():
    result = await search_indexer.reindex_all()
    return {"success": True, "data": result}


@router.post("/database/cache-refresh")
async def trigger_cache_refresh():
    from app.services.database_service import DatabaseService
    async with get_db() as session:
        await cache_service.warm(DatabaseService(session))
    return {"success": True, "data": {"cache_warmed": True}}
