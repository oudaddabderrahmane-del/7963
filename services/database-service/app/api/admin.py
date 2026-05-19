import logging
from typing import Optional
from fastapi import APIRouter, HTTPException, Query

from app.services.import_engine import import_engine
from app.services.search_indexer import search_indexer
from app.services.cache_service import cache_service
from app.services.deduplication_service import dedup_service
from common_pkg.database.session import async_session_maker

logger = logging.getLogger("admin")
admin_router = APIRouter(prefix="/database/admin")


@admin_router.get("/status")
async def admin_status():
    stats = await import_engine.get_stats()
    return {"success": True, "data": stats}


@admin_router.get("/jobs")
async def admin_jobs(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100)):
    jobs = await import_engine.get_jobs(page=page, page_size=page_size)
    return {"success": True, "data": jobs, "total": len(jobs), "page": page}


@admin_router.post("/import")
async def admin_import(
    source: str = Query(..., description="Import source (wikipedia_cars, wikipedia_bikes, wikipedia_trucks, wikipedia_cycling, wikipedia_tracks)"),
    importer_type: str = Query("auto", description="Importer type"),
):
    job = await import_engine.run_import(source=source, importer_type=importer_type)
    return {"success": True, "data": job.to_dict()}


@admin_router.post("/import-all")
async def admin_import_all():
    jobs = await import_engine.run_all()
    combined = {
        "imported": sum((j.result.imported if j.result else 0) for j in jobs),
        "updated": sum((j.result.updated if j.result else 0) for j in jobs),
        "failed": sum((j.result.failed if j.result else 0) for j in jobs),
        "jobs": [j.to_dict() for j in jobs],
    }
    return {"success": True, "data": combined}


@admin_router.post("/reindex")
async def admin_reindex():
    result = await search_indexer.reindex_all()
    return {"success": True, "data": result}


@admin_router.post("/cache-refresh")
async def admin_cache_refresh():
    from app.services.database_service import DatabaseService
    async with async_session_maker() as session:
        await cache_service.warm(DatabaseService(session))
    return {"success": True, "data": {"cache_warmed": True}}


@admin_router.get("/duplicates")
async def admin_duplicates():
    result = await dedup_service.find_and_report()
    return {"success": True, "data": result}


@admin_router.post("/duplicates/merge")
async def admin_merge_duplicates(
    source_id: str = Query(...),
    target_id: str = Query(...),
    model_type: str = Query("model", regex="^(company|model|track)$"),
):
    result = await dedup_service.merge_duplicates(source_id, target_id, model_type)
    return {"success": True, "data": result}


@admin_router.get("/logs")
async def admin_logs(page: int = Query(1, ge=1), page_size: int = Query(50, ge=1, le=200)):
    jobs = await import_engine.get_jobs(page=page, page_size=page_size)
    errors = []
    for j in jobs:
        if j.get("result") and j["result"].get("errors"):
            for err in j["result"]["errors"][:5]:
                errors.append({"job_source": j.get("source"), "error": err})
    return {"success": True, "data": {"jobs": jobs, "errors": errors}}


@admin_router.get("/stats")
async def admin_stats():
    stats = await import_engine.get_stats()
    return {"success": True, "data": stats}
