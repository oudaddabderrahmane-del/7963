import json
import hashlib
from sqlalchemy import select, or_, text
from sqlalchemy.ext.asyncio import AsyncSession
from common_pkg.utils.helpers import paginate
from app.config import settings
from app.services.vector_store import VectorStore

try:
    from redis.asyncio import Redis
    redis_client = Redis.from_url(settings.REDIS_URL, decode_responses=True)
except Exception:
    redis_client = None

SEARCH_WEIGHTS = {
    "embedding_similarity": 0.5,
    "popularity": 0.2,
    "engagement": 0.2,
    "freshness": 0.1,
}

SEARCHABLE_ENTITIES = ["riders", "videos", "companies", "vehicles", "posts", "jobs"]

_vector_store: VectorStore | None = None


def _get_vector_store() -> VectorStore:
    global _vector_store
    if _vector_store is None:
        _vector_store = VectorStore()
    return _vector_store


def _cache_key(query: str, entity_type: str, page: int) -> str:
    raw = f"search:{query}:{entity_type}:{page}"
    return f"search_cache:{hashlib.md5(raw.encode()).hexdigest()}"


async def _get_cached(key: str) -> dict | None:
    if not redis_client:
        return None
    try:
        data = await redis_client.get(key)
        return json.loads(data) if data else None
    except Exception:
        return None


async def _set_cache(key: str, data: dict, ttl: int = 60) -> None:
    if not redis_client:
        return
    try:
        await redis_client.setex(key, ttl, json.dumps(data, default=str))
    except Exception:
        pass


async def search_all(
    db: AsyncSession,
    query: str,
    page: int,
    page_size: int,
    entity_type: str = "all",
) -> dict:
    cache_key = _cache_key(query, entity_type, page)
    cached = await _get_cached(cache_key)
    if cached:
        return cached

    results = {}
    totals = {}
    entities = SEARCHABLE_ENTITIES if entity_type == "all" else [entity_type]

    for ent in entities:
        search_fn = {
            "riders": _search_riders,
            "videos": _search_videos,
            "companies": _search_companies,
            "vehicles": _search_vehicles,
            "posts": _search_posts,
            "jobs": _search_jobs,
        }.get(ent)
        if search_fn:
            items, total = await search_fn(db, query, page, page_size)
            results[ent] = items
            totals[ent] = total

    output = {
        "query": query,
        "results": results,
        "totals": totals,
        "page": page,
        "page_size": page_size,
    }

    await _set_cache(cache_key, output)
    return output


async def _search_riders(db: AsyncSession, query: str, page: int, page_size: int) -> tuple[list, int]:
    from common_pkg.models.user import User
    stmt = select(User).where(
        or_(
            User.username.ilike(f"%{query}%"),
            User.display_name.ilike(f"%{query}%"),
            User.email.ilike(f"%{query}%"),
        )
    )
    items, total, _, _ = await paginate(stmt, page, page_size, db)
    return [{"id": u.id, "username": u.username, "display_name": u.display_name, "avatar_url": u.avatar_url} for u in items], total


async def _search_videos(db: AsyncSession, query: str, page: int, page_size: int) -> tuple[list, int]:
    stmt = text("SELECT id, title, description FROM videos WHERE title ILIKE :q OR description ILIKE :q")
    result = await db.execute(stmt, {"q": f"%{query}%"})
    rows = result.fetchall()
    total = len(rows)
    items = [{"id": str(r[0]), "title": r[1], "description": r[2]} for r in rows]
    return items, total


async def _search_companies(db: AsyncSession, query: str, page: int, page_size: int) -> tuple[list, int]:
    stmt = text("SELECT id, name, description FROM companies WHERE name ILIKE :q OR description ILIKE :q")
    result = await db.execute(stmt, {"q": f"%{query}%"})
    rows = result.fetchall()
    total = len(rows)
    items = [{"id": str(r[0]), "name": r[1], "description": r[2]} for r in rows]
    return items, total


async def _search_vehicles(db: AsyncSession, query: str, page: int, page_size: int) -> tuple[list, int]:
    stmt = text("SELECT id, make, model, year FROM vehicles WHERE make ILIKE :q OR model ILIKE :q")
    result = await db.execute(stmt, {"q": f"%{query}%"})
    rows = result.fetchall()
    total = len(rows)
    items = [{"id": str(r[0]), "make": r[1], "model": r[2], "year": r[3]} for r in rows]
    return items, total


async def _search_posts(db: AsyncSession, query: str, page: int, page_size: int) -> tuple[list, int]:
    stmt = text("SELECT id, title, content FROM posts WHERE title ILIKE :q OR content ILIKE :q")
    result = await db.execute(stmt, {"q": f"%{query}%"})
    rows = result.fetchall()
    total = len(rows)
    items = [{"id": str(r[0]), "title": r[1], "content": r[2]} for r in rows]
    return items, total


async def _search_jobs(db: AsyncSession, query: str, page: int, page_size: int) -> tuple[list, int]:
    stmt = text("SELECT id, title, company, location FROM jobs WHERE title ILIKE :q OR company ILIKE :q OR location ILIKE :q")
    result = await db.execute(stmt, {"q": f"%{query}%"})
    rows = result.fetchall()
    total = len(rows)
    items = [{"id": str(r[0]), "title": r[1], "company": r[2], "location": r[3]} for r in rows]
    return items, total


async def get_suggestions(db: AsyncSession, query: str, limit: int = 10) -> list[str]:
    cache_key = f"suggest:{hashlib.md5(query.encode()).hexdigest()}:{limit}"
    cached = await _get_cached(cache_key)
    if cached:
        return cached.get("suggestions", [])

    suggestions = set()
    from common_pkg.models.user import User
    stmt = select(User.username).where(User.username.ilike(f"%{query}%")).limit(limit)
    result = await db.execute(stmt)
    for row in result.scalars().all():
        suggestions.add(row)

    stmt2 = text("SELECT title FROM videos WHERE title ILIKE :q LIMIT :lim")
    result2 = await db.execute(stmt2, {"q": f"%{query}%", "lim": limit})
    for row in result2.scalars().all():
        suggestions.add(row)

    output = list(suggestions)[:limit]
    await _set_cache(cache_key, {"suggestions": output})
    return output


async def semantic_search(
    db: AsyncSession,
    query: str,
    entity_type: str,
    page: int,
    page_size: int,
) -> dict:
    vs = _get_vector_store()
    embedding = vs.get_embedding(query)
    ids, scores = vs.search(embedding, k=page_size)

    entities = SEARCHABLE_ENTITIES if entity_type == "all" else [entity_type]
    results = {}
    for ent in entities:
        results[ent] = [{"id": id, "score": score} for id, score in zip(ids, scores)]

    return {"query": query, "results": results, "page": page, "page_size": page_size}


async def keyword_search(
    db: AsyncSession,
    query: str,
    entity_type: str,
    page: int,
    page_size: int,
) -> dict:
    return await search_all(db, query, page, page_size, entity_type)


async def index_content(
    db: AsyncSession,
    entity_type: str,
    entity_id: str,
    text: str,
    embedding: list[float] | None = None,
) -> None:
    vs = _get_vector_store()
    if embedding is None:
        embedding = vs.get_embedding(text)
    vs.add_embedding(f"{entity_type}:{entity_id}", embedding)
