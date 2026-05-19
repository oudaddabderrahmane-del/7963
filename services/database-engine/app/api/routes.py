import logging
import random
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query
from starlette import status

from app.config import settings

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1")


def get_store() -> dict[str, Any]:
    from app.main import _DATA_STORE
    return _DATA_STORE


def get_pickle_service():
    from app.main import _PICKLE_SERVICE
    return _PICKLE_SERVICE


def get_cache_service():
    from app.main import _CACHE_SERVICE
    return _CACHE_SERVICE


def paginate(data: list, limit: int, offset: int) -> dict:
    total = len(data)
    sliced = data[offset:offset + limit]
    return {"data": sliced, "total": total, "limit": limit, "offset": offset}


# ── Pickle Management ────────────────────────────────────────────────


@router.get("/pickle/stats")
async def pickle_stats(
    store: dict = Depends(get_store),
    psrv=Depends(get_pickle_service),
):
    pickles = psrv.list_pickles()
    total_records = sum(p.record_count for p in pickles)
    total_size_mb = sum(p.compressed_size_mb for p in pickles)
    return {
        "data": {
            "total_pickles": len(pickles),
            "total_records": total_records,
            "total_size_mb": round(total_size_mb, 2),
            "pickles": [p.model_dump() for p in pickles],
            "loaded_datasets": list(store.keys()),
        }
    }


@router.get("/pickle/list")
async def pickle_list(psrv=Depends(get_pickle_service)):
    pickles = psrv.list_pickles()
    return {"data": [p.model_dump() for p in pickles], "total": len(pickles)}


@router.post("/pickle/load")
async def pickle_load(name: str = Query(...), psrv=Depends(get_pickle_service)):
    try:
        data = psrv.load_pickle(name)
        store = get_store()
        store[name] = data
        return {"data": {"name": name, "records": len(data) if isinstance(data, list) else 0}}
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail=f"Pickle dataset '{name}' not found")


@router.post("/pickle/rebuild")
async def pickle_rebuild():
    from app.generators.pickle_generator import PickleGenerator
    from app.services.pickle_service import PickleService
    from app.services.deduplication_service import DeduplicationService
    from app.services.slug_service import SlugService
    from app.config import settings as cfg

    psrv = PickleService()
    dedup = DeduplicationService()
    slug = SlugService()
    gen = PickleGenerator(cfg, psrv, dedup, slug)
    task_id = f"rebuild-{random.randint(1000, 9999)}"
    import threading
    thread = threading.Thread(target=gen.generate_all, daemon=True)
    thread.start()
    return {"data": {"task_id": task_id, "status": "started"}}


@router.post("/pickle/rebuild/{dataset}")
async def pickle_rebuild_single(dataset: str):
    from app.generators.pickle_generator import PickleGenerator
    from app.services.pickle_service import PickleService
    from app.services.deduplication_service import DeduplicationService
    from app.services.slug_service import SlugService
    from app.config import settings as cfg

    psrv = PickleService()
    dedup = DeduplicationService()
    slug = SlugService()
    gen = PickleGenerator(cfg, psrv, dedup, slug)
    task_id = f"rebuild-{dataset}-{random.randint(1000, 9999)}"
    import threading
    thread = threading.Thread(target=gen.generate_single, args=(dataset,), daemon=True)
    thread.start()
    return {"data": {"task_id": task_id, "dataset": dataset, "status": "started"}}


@router.get("/pickle/info/{name}")
async def pickle_info(name: str, psrv=Depends(get_pickle_service)):
    try:
        info = psrv.get_pickle_info(name)
        return {"data": info}
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail=f"Pickle dataset '{name}' not found")


@router.delete("/pickle/{name}")
async def pickle_delete(name: str, psrv=Depends(get_pickle_service)):
    try:
        psrv.delete_pickle(name)
        store = get_store()
        store.pop(name, None)
        return {"data": {"name": name, "deleted": True}}
    except Exception as exc:
        raise HTTPException(status_code=404, detail=str(exc))


# ── Search ───────────────────────────────────────────────────────────


def _search_in_store(q: str, store: dict, types: list[str] | None = None) -> list[dict]:
    q = q.lower().strip()
    results: list[dict] = []
    for ds_name, records in store.items():
        if not isinstance(records, list):
            continue
        for rec in records:
            if not isinstance(rec, dict):
                continue
            candidate = " ".join(str(v) for v in rec.values()).lower()
            if q in candidate:
                rec_type = rec.get("type", rec.get("vehicle_type", ds_name.rstrip("s")))
                if types and rec_type not in types:
                    continue
                score = _compute_match_score(q, candidate)
                results.append({"id": rec.get("id", ""), "type": rec_type, "score": score, "data": rec})
    results.sort(key=lambda x: x["score"], reverse=True)
    return results


def _compute_match_score(query: str, text: str) -> float:
    count = text.count(query)
    pos = text.index(query) if query in text else len(text)
    return count * 10 - pos * 0.1 + len(query) * 0.5


def _fuzzy_match(query: str, text: str, threshold: int = 80) -> float:
    try:
        from rapidfuzz import fuzz
        return fuzz.partial_ratio(query, text)
    except ImportError:
        q = query.lower()
        t = text.lower()
        if q in t:
            return 100.0
        common = sum(1 for c in q if c in t)
        return (common / max(len(q), 1)) * 100


@router.get("/search")
async def search(
    q: str = Query(""),
    types: str = Query(""),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    store: dict = Depends(get_store),
):
    if not q:
        return {"data": [], "total": 0, "limit": limit, "offset": offset}
    type_list = [t.strip() for t in types.split(",") if t.strip()] or None
    results = _search_in_store(q, store, type_list)
    return paginate(results, limit, offset)


@router.get("/search/autocomplete")
async def search_autocomplete(
    q: str = Query(""),
    limit: int = Query(8, ge=1, le=50),
    store: dict = Depends(get_store),
):
    if not q:
        return {"data": [], "total": 0, "limit": limit, "offset": 0}
    q = q.lower().strip()
    suggestions: list[dict] = []
    seen: set = set()
    for records in store.values():
        if not isinstance(records, list):
            continue
        for rec in records:
            if not isinstance(rec, dict):
                continue
            name = str(rec.get("name", "")).lower()
            company = str(rec.get("company", "")).lower()
            if name.startswith(q) and name not in seen:
                seen.add(name)
                suggestions.append({"text": rec.get("name", ""), "type": rec.get("type", "unknown")})
            if company.startswith(q) and company not in seen:
                seen.add(company)
                suggestions.append({"text": rec.get("company", ""), "type": "company"})
            if len(suggestions) >= limit:
                break
        if len(suggestions) >= limit:
            break
    return {"data": suggestions[:limit], "total": len(suggestions[:limit]), "limit": limit, "offset": 0}


@router.get("/search/fuzzy")
async def search_fuzzy(
    q: str = Query(""),
    threshold: int = Query(80, ge=1, le=100),
    limit: int = Query(20, ge=1, le=100),
    store: dict = Depends(get_store),
):
    if not q:
        return {"data": [], "total": 0, "limit": limit, "offset": 0}
    results: list[dict] = []
    for records in store.values():
        if not isinstance(records, list):
            continue
        for rec in records:
            if not isinstance(rec, dict):
                continue
            text = " ".join(str(v) for v in rec.values())
            score = _fuzzy_match(q, text, threshold)
            if score >= threshold:
                rec_type = rec.get("type", rec.get("vehicle_type", "unknown"))
                results.append({"id": rec.get("id", ""), "type": rec_type, "score": round(score, 2), "data": rec})
    results.sort(key=lambda x: x["score"], reverse=True)
    return paginate(results, limit, 0)


@router.post("/search/by-specs")
async def search_by_specs(
    body: dict,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    store: dict = Depends(get_store),
):
    hp_min = body.get("hp_min")
    hp_max = body.get("hp_max")
    weight_max = body.get("weight_max")
    top_speed_min = body.get("top_speed_min")
    year_min = body.get("year_min")
    year_max = body.get("year_max")
    category = body.get("category")
    vtype = body.get("type")
    country = body.get("country")
    company = body.get("company")

    results: list[dict] = []
    for records in store.values():
        if not isinstance(records, list):
            continue
        for rec in records:
            if not isinstance(rec, dict):
                continue
            if hp_min is not None and (rec.get("hp") is None or float(rec["hp"]) < hp_min):
                continue
            if hp_max is not None and (rec.get("hp") is None or float(rec["hp"]) > hp_max):
                continue
            if weight_max is not None and (rec.get("weight_kg") is None or float(rec["weight_kg"]) > weight_max):
                continue
            if top_speed_min is not None and (rec.get("top_speed_kmh") is None or float(rec["top_speed_kmh"]) < top_speed_min):
                continue
            if year_min is not None and (rec.get("year") is None or int(rec["year"]) < year_min):
                continue
            if year_max is not None and (rec.get("year") is None or int(rec["year"]) > year_max):
                continue
            if category and rec.get("category", "").lower() != category.lower():
                continue
            if vtype and rec.get("type", rec.get("vehicle_type", "")).lower() != vtype.lower():
                continue
            if country and rec.get("country", "").lower() != country.lower():
                continue
            if company and rec.get("company", "").lower() != company.lower():
                continue
            results.append(rec)
    return paginate(results, limit, offset)


# ── Vehicles ─────────────────────────────────────────────────────────


@router.get("/vehicles")
async def list_vehicles(
    type: str = Query(""),
    category: str = Query(""),
    company: str = Query(""),
    country: str = Query(""),
    year_min: int | None = Query(None),
    year_max: int | None = Query(None),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    store: dict = Depends(get_store),
):
    vehicles = store.get("vehicles", [])
    if not isinstance(vehicles, list):
        vehicles = []
    filtered = []
    for v in vehicles:
        if not isinstance(v, dict):
            continue
        if type and v.get("vehicle_type", "").lower() != type.lower():
            continue
        if category and v.get("category", "").lower() != category.lower():
            continue
        if company and v.get("company", "").lower() != company.lower():
            continue
        if country and v.get("country", "").lower() != country.lower():
            continue
        if year_min is not None and (v.get("year") is None or int(v["year"]) < year_min):
            continue
        if year_max is not None and (v.get("year") is None or int(v["year"]) > year_max):
            continue
        filtered.append(v)
    return paginate(filtered, limit, offset)


@router.get("/vehicles/{vid}")
async def vehicle_detail(vid: str, store: dict = Depends(get_store)):
    vehicles = store.get("vehicles", [])
    if not isinstance(vehicles, list):
        vehicles = []
    for v in vehicles:
        if isinstance(v, dict) and v.get("id") == vid:
            return {"data": v}
    raise HTTPException(status_code=404, detail=f"Vehicle '{vid}' not found")


@router.get("/vehicles/{vid}/similar")
async def vehicle_similar(
    vid: str,
    limit: int = Query(10, ge=1, le=50),
    store: dict = Depends(get_store),
):
    vehicles = store.get("vehicles", [])
    if not isinstance(vehicles, list):
        raise HTTPException(status_code=404, detail="No vehicles loaded")

    target = None
    for v in vehicles:
        if isinstance(v, dict) and v.get("id") == vid:
            target = v
            break
    if not target:
        raise HTTPException(status_code=404, detail=f"Vehicle '{vid}' not found")

    recommendations = store.get("recommendations", {})
    if isinstance(recommendations, dict) and vid in recommendations:
        similar_ids = recommendations[vid][:limit]
        similar = [v for v in vehicles if isinstance(v, dict) and v.get("id") in similar_ids]
        return {"data": similar, "total": len(similar), "limit": limit, "offset": 0}

    cat = target.get("category", "")
    similar = [v for v in vehicles if isinstance(v, dict) and v.get("id") != vid and v.get("category") == cat]
    similar.sort(key=lambda x: _spec_similarity(target, x), reverse=True)
    return paginate(similar, limit, 0)


def _spec_similarity(a: dict, b: dict) -> float:
    score = 0.0
    for key in ("hp", "weight_kg", "top_speed_kmh", "year"):
        va = a.get(key)
        vb = b.get(key)
        if va is not None and vb is not None:
            try:
                diff = abs(float(va) - float(vb))
                score -= diff / (max(float(va), float(vb)) + 1)
            except (ValueError, TypeError):
                pass
    if a.get("company") == b.get("company"):
        score += 50
    if a.get("country") == b.get("country"):
        score += 20
    if a.get("drivetrain") == b.get("drivetrain"):
        score += 10
    return score


@router.get("/vehicles/random")
async def vehicle_random(
    count: int = Query(5, ge=1, le=50),
    store: dict = Depends(get_store),
):
    vehicles = store.get("vehicles", [])
    if not isinstance(vehicles, list) or not vehicles:
        return {"data": [], "total": 0, "limit": count, "offset": 0}
    chosen = random.sample(vehicles, min(count, len(vehicles)))
    return {"data": chosen, "total": len(chosen), "limit": count, "offset": 0}


@router.get("/vehicles/by-company/{company}")
async def vehicles_by_company(
    company: str,
    limit: int = Query(20, ge=1, le=100),
    store: dict = Depends(get_store),
):
    vehicles = store.get("vehicles", [])
    if not isinstance(vehicles, list):
        vehicles = []
    filtered = [v for v in vehicles if isinstance(v, dict) and v.get("company", "").lower() == company.lower()]
    return paginate(filtered, limit, 0)


@router.get("/vehicles/by-country/{country}")
async def vehicles_by_country(
    country: str,
    limit: int = Query(20, ge=1, le=100),
    store: dict = Depends(get_store),
):
    vehicles = store.get("vehicles", [])
    if not isinstance(vehicles, list):
        vehicles = []
    filtered = [v for v in vehicles if isinstance(v, dict) and v.get("country", "").lower() == country.lower()]
    return paginate(filtered, limit, 0)


# ── Tracks ───────────────────────────────────────────────────────────


@router.get("/tracks")
async def list_tracks(
    country: str = Query(""),
    type: str = Query(""),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    store: dict = Depends(get_store),
):
    tracks = store.get("tracks", [])
    if not isinstance(tracks, list):
        tracks = []
    filtered = []
    for t in tracks:
        if not isinstance(t, dict):
            continue
        if country and t.get("country", "").lower() != country.lower():
            continue
        if type and t.get("type", "").lower() != type.lower():
            continue
        filtered.append(t)
    return paginate(filtered, limit, offset)


@router.get("/tracks/{tid}")
async def track_detail(tid: str, store: dict = Depends(get_store)):
    tracks = store.get("tracks", [])
    if not isinstance(tracks, list):
        tracks = []
    for t in tracks:
        if isinstance(t, dict) and t.get("id") == tid:
            return {"data": t}
    raise HTTPException(status_code=404, detail=f"Track '{tid}' not found")


@router.get("/tracks/by-country/{country}")
async def tracks_by_country(country: str, store: dict = Depends(get_store)):
    tracks = store.get("tracks", [])
    if not isinstance(tracks, list):
        tracks = []
    filtered = [t for t in tracks if isinstance(t, dict) and t.get("country", "").lower() == country.lower()]
    return {"data": filtered, "total": len(filtered), "limit": len(filtered), "offset": 0}


@router.get("/tracks/by-type/{type}")
async def tracks_by_type(type: str, store: dict = Depends(get_store)):
    tracks = store.get("tracks", [])
    if not isinstance(tracks, list):
        tracks = []
    filtered = [t for t in tracks if isinstance(t, dict) and t.get("type", "").lower() == type.lower()]
    return {"data": filtered, "total": len(filtered), "limit": len(filtered), "offset": 0}


@router.get("/tracks/longest")
async def tracks_longest(limit: int = Query(10, ge=1, le=50), store: dict = Depends(get_store)):
    tracks = store.get("tracks", [])
    if not isinstance(tracks, list):
        tracks = []
    sorted_tracks = sorted(
        [t for t in tracks if isinstance(t, dict) and t.get("length_km") is not None],
        key=lambda x: float(x["length_km"]),
        reverse=True,
    )
    return paginate(sorted_tracks, limit, 0)


@router.get("/tracks/shortest")
async def tracks_shortest(limit: int = Query(10, ge=1, le=50), store: dict = Depends(get_store)):
    tracks = store.get("tracks", [])
    if not isinstance(tracks, list):
        tracks = []
    sorted_tracks = sorted(
        [t for t in tracks if isinstance(t, dict) and t.get("length_km") is not None],
        key=lambda x: float(x["length_km"]),
    )
    return paginate(sorted_tracks, limit, 0)


@router.get("/tracks/rankings/{tid}")
async def track_rankings(tid: str, store: dict = Depends(get_store)):
    tracks = store.get("tracks", [])
    if not isinstance(tracks, list):
        tracks = []
    for t in tracks:
        if isinstance(t, dict) and t.get("id") == tid:
            rankings = {
                "track_id": tid,
                "track_name": t.get("name"),
                "lap_record": t.get("lap_record"),
                "lap_record_vehicle": t.get("lap_record_vehicle"),
                "lap_record_driver": t.get("lap_record_driver"),
                "lap_record_year": t.get("lap_record_year"),
            }
            return {"data": rankings}
    raise HTTPException(status_code=404, detail=f"Track '{tid}' not found")


# ── Games ────────────────────────────────────────────────────────────


@router.get("/games")
async def list_games(
    genre: str = Query(""),
    platform: str = Query(""),
    year_min: int | None = Query(None),
    year_max: int | None = Query(None),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    store: dict = Depends(get_store),
):
    games = store.get("games", [])
    if not isinstance(games, list):
        games = []
    filtered = []
    for g in games:
        if not isinstance(g, dict):
            continue
        if genre and g.get("genre", "").lower() != genre.lower():
            continue
        if platform and platform.lower() not in [p.lower() for p in g.get("platform", [])]:
            continue
        if year_min is not None and (g.get("release_year") is None or int(g["release_year"]) < year_min):
            continue
        if year_max is not None and (g.get("release_year") is None or int(g["release_year"]) > year_max):
            continue
        filtered.append(g)
    return paginate(filtered, limit, offset)


@router.get("/games/{gid}")
async def game_detail(gid: str, store: dict = Depends(get_store)):
    games = store.get("games", [])
    if not isinstance(games, list):
        games = []
    for g in games:
        if isinstance(g, dict) and g.get("id") == gid:
            return {"data": g}
    raise HTTPException(status_code=404, detail=f"Game '{gid}' not found")


@router.get("/games/by-developer/{developer}")
async def games_by_developer(developer: str, store: dict = Depends(get_store)):
    games = store.get("games", [])
    if not isinstance(games, list):
        games = []
    filtered = [g for g in games if isinstance(g, dict) and g.get("developer", "").lower() == developer.lower()]
    return {"data": filtered, "total": len(filtered), "limit": len(filtered), "offset": 0}


# ── Companies ────────────────────────────────────────────────────────


@router.get("/companies")
async def list_companies(
    country: str = Query(""),
    type: str = Query(""),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    store: dict = Depends(get_store),
):
    companies = store.get("companies", [])
    if not isinstance(companies, list):
        companies = []
    filtered = []
    for c in companies:
        if not isinstance(c, dict):
            continue
        if country and c.get("country", "").lower() != country.lower():
            continue
        if type and type.lower() not in [vt.lower() for vt in c.get("vehicle_types", [])]:
            continue
        filtered.append(c)
    return paginate(filtered, limit, offset)


@router.get("/companies/{cid}")
async def company_detail(cid: str, store: dict = Depends(get_store)):
    companies = store.get("companies", [])
    if not isinstance(companies, list):
        companies = []
    for c in companies:
        if isinstance(c, dict) and c.get("id") == cid:
            return {"data": c}
    raise HTTPException(status_code=404, detail=f"Company '{cid}' not found")


@router.get("/companies/{cid}/vehicles")
async def company_vehicles(cid: str, store: dict = Depends(get_store)):
    companies = store.get("companies", [])
    vehicles = store.get("vehicles", [])
    if not isinstance(companies, list) or not isinstance(vehicles, list):
        return {"data": [], "total": 0, "limit": 0, "offset": 0}
    company_name = None
    for c in companies:
        if isinstance(c, dict) and c.get("id") == cid:
            company_name = c.get("name")
            break
    if not company_name:
        raise HTTPException(status_code=404, detail=f"Company '{cid}' not found")
    filtered = [v for v in vehicles if isinstance(v, dict) and v.get("company", "").lower() == company_name.lower()]
    return {"data": filtered, "total": len(filtered), "limit": len(filtered), "offset": 0}


# ── Recommendations ──────────────────────────────────────────────────


def _load_or_compute(store: dict, key: str, fallback: list) -> list:
    val = store.get(key, fallback)
    if isinstance(val, list):
        return val
    return fallback


@router.get("/recommendations/trending")
async def recommendations_trending(
    limit: int = Query(20, ge=1, le=100),
    store: dict = Depends(get_store),
):
    trending = store.get("trending", [])
    if isinstance(trending, list):
        return paginate(trending, limit, 0)
    return paginate([], limit, 0)


@router.get("/recommendations/popular")
async def recommendations_popular(
    limit: int = Query(20, ge=1, le=100),
    store: dict = Depends(get_store),
):
    popular = store.get("popular", [])
    if isinstance(popular, list):
        return paginate(popular, limit, 0)
    return paginate([], limit, 0)


@router.get("/recommendations/hot-picks")
async def recommendations_hot_picks(
    limit: int = Query(10, ge=1, le=50),
    store: dict = Depends(get_store),
):
    trending = store.get("trending", [])
    popular = store.get("popular", [])
    combined: list[dict] = []
    seen_ids: set = set()
    for item in trending:
        if isinstance(item, dict):
            iid = item.get("id")
            if iid and iid not in seen_ids:
                seen_ids.add(iid)
                combined.append(item)
    for item in popular:
        if isinstance(item, dict):
            iid = item.get("id")
            if iid and iid not in seen_ids:
                seen_ids.add(iid)
                combined.append(item)
    combined.sort(key=lambda x: x.get("score", 0), reverse=True)
    return paginate(combined, limit, 0)


@router.get("/recommendations/category/{category}")
async def recommendations_category(
    category: str,
    limit: int = Query(10, ge=1, le=50),
    store: dict = Depends(get_store),
):
    vehicles = store.get("vehicles", [])
    if not isinstance(vehicles, list):
        return paginate([], limit, 0)
    filtered = [v for v in vehicles if isinstance(v, dict) and v.get("category", "").lower() == category.lower()]
    popular_map: dict[str, float] = {}
    popular = store.get("popular", [])
    if isinstance(popular, list):
        for p in popular:
            if isinstance(p, dict):
                popular_map[p.get("id", "")] = p.get("score", 0)
    filtered.sort(key=lambda x: popular_map.get(x.get("id", ""), 0), reverse=True)
    return paginate(filtered, limit, 0)


@router.get("/recommendations/vehicle-of-the-day")
async def vehicle_of_the_day(store: dict = Depends(get_store)):
    vehicles = store.get("vehicles", [])
    if not isinstance(vehicles, list) or not vehicles:
        return {"data": None}
    popular = store.get("popular", [])
    popular_map: dict[str, float] = {}
    if isinstance(popular, list):
        for p in popular:
            if isinstance(p, dict):
                popular_map[p.get("id", "")] = p.get("score", 0)
    scored = [(v, popular_map.get(v.get("id", ""), 0)) for v in vehicles if isinstance(v, dict)]
    scored.sort(key=lambda x: x[1], reverse=True)
    top = scored[:max(1, len(scored) // 10)]
    if not top:
        return {"data": random.choice(vehicles) if vehicles else None}
    chosen = random.choice(top)
    return {"data": chosen[0]}
