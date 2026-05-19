from typing import Optional
from fastapi import APIRouter, HTTPException, Query, Path
from sqlalchemy import select, func

from app.core.database import db
from app.core.redis_manager import redis_manager
from app.core.elasticsearch_manager import es_manager
from app.models.project import Project, ProjectTask
from app.utils.pagination import PageParams, paginate
from app.utils.serializers import serialize_rows
from app.utils.compression import json_response

router = APIRouter(prefix="/api/v1/projects", tags=["projects"])


@router.get("")
async def list_projects(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    category: Optional[str] = None,
    status: Optional[str] = None,
    sort: Optional[str] = "popularity_score",
    order: Optional[str] = "desc",
):
    cache_key = f"projects:list:{page}:{size}:{category}:{status}:{sort}"
    cached = await redis_manager.get("api", cache_key)
    if cached:
        return json_response(cached)

    query = select(Project).where(Project.is_public == True)

    if category:
        query = query.where(Project.category == category)
    if status:
        query = query.where(Project.status == status)

    sort_col = getattr(Project, sort, Project.popularity_score)
    query = query.order_by(sort_col.desc() if order == "desc" else sort_col.asc())

    result = await db.paginate(query, page=page, page_size=size)
    items = serialize_rows(result["items"])
    response_data = paginate(items, result["total"], PageParams(page=page, size=size)).to_dict()
    await redis_manager.set("api", cache_key, response_data)
    return json_response(response_data)


@router.get("/{project_id}")
async def get_project(project_id: str = Path(...)):
    row = await db.fetch_one(
        Project.__table__.select().where(Project.id == project_id)
    )
    if not row:
        raise HTTPException(status_code=404, detail="Project not found")
    return json_response(serialize_rows([row])[0])


@router.get("/{project_id}/tasks")
async def get_project_tasks(
    project_id: str = Path(...),
    status: Optional[str] = None,
):
    query = select(ProjectTask).where(ProjectTask.project_id == project_id)
    if status:
        query = query.where(ProjectTask.status == status)
    query = query.order_by(ProjectTask.sort_order)
    rows = await db.fetch_all(query)
    return json_response(serialize_rows(rows))


@router.get("/search/elastic")
async def search_projects_es(
    q: str = Query(..., min_length=1),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
):
    es_query = {
        "multi_match": {
            "query": q,
            "fields": ["title^3", "description", "technologies", "tags"],
            "fuzziness": "AUTO",
        }
    }
    result = await es_manager.search("projects", es_query, size=size, from_=(page - 1) * size)
    hits = result.get("hits", {})
    return json_response({
        "items": [{"id": hit["_source"].get("id", hit["_id"]), "score": hit["_score"], **hit["_source"]} for hit in hits.get("hits", [])],
        "total": hits.get("total", {}).get("value", 0),
    })
