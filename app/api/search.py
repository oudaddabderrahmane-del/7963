from fastapi import APIRouter, Query
from app.services.search_engine import global_search

router = APIRouter(prefix="/api/v1/search", tags=["search"])


@router.get("/")
async def global_search_endpoint(
    q: str = Query(..., min_length=1),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=50),
):
    results = await global_search.search_all(q, page, page_size)
    return {"success": True, **results}


@router.get("/suggest")
async def search_suggestions(
    q: str = Query(..., min_length=1),
    limit: int = Query(5, ge=1, le=20),
):
    suggestions = await global_search.get_suggestions(q, limit)
    return {"success": True, "data": suggestions}
