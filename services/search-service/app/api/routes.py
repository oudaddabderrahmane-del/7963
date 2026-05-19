from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from common_pkg.database.session import get_db
from common_pkg.security.rbac import get_current_user, optional_current_user
from app.services.search_service import (
    search_all,
    get_suggestions,
    semantic_search,
    keyword_search,
    index_content,
)

router = APIRouter(prefix="/api/v1/search", tags=["search"])


@router.get("/")
async def search(
    q: str = Query(..., min_length=1),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    entity_type: str = Query("all", regex="^(rider|video|company|vehicle|post|job|all)$"),
    db: AsyncSession = Depends(get_db),
    current_user: dict | None = Depends(optional_current_user),
):
    return await search_all(db, q, page, page_size, entity_type)


@router.get("/suggest")
async def suggest(
    q: str = Query(..., min_length=1),
    limit: int = Query(10, ge=1, le=20),
    db: AsyncSession = Depends(get_db),
):
    return await get_suggestions(db, q, limit)


@router.get("/semantic")
async def semantic(
    q: str = Query(..., min_length=1),
    entity_type: str = Query("all", regex="^(rider|video|company|vehicle|post|job|all)$"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    return await semantic_search(db, q, entity_type, page, page_size)


@router.get("/keyword")
async def keyword(
    q: str = Query(..., min_length=1),
    entity_type: str = Query("all", regex="^(rider|video|company|vehicle|post|job|all)$"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    return await keyword_search(db, q, entity_type, page, page_size)


@router.post("/index")
async def reindex(
    body: dict,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    entity_type = body.get("entity_type")
    entity_id = body.get("entity_id")
    text = body.get("text")
    embedding = body.get("embedding")
    if not all([entity_type, entity_id, text]):
        raise HTTPException(status_code=422, detail="entity_type, entity_id, and text are required")
    await index_content(db, entity_type, entity_id, text, embedding)
    return {"status": "indexed"}
