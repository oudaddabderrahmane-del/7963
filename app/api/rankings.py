from typing import Optional
from fastapi import APIRouter, Query
from sqlalchemy import select, desc

from app.core.database import db
from app.models.ranking import RiderRanking, LeaderboardEntry
from app.models.rider import RiderProfile

router = APIRouter(prefix="/api/v1/rankings", tags=["rankings"])


@router.get("/global")
async def global_rankings(
    category: Optional[str] = Query(None),
    country: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
):
    query = select(RiderRanking)
    if category:
        query = query.where(RiderRanking.category == category)
    if country:
        query = query.where(RiderRanking.country == country)
    query = query.order_by(RiderRanking.global_rank).offset((page - 1) * page_size).limit(page_size)
    rows = await db.fetch_all(query)

    return {
        "success": True,
        "data": [
            {
                "rider_id": str(r.rider_id),
                "category": r.category,
                "country": r.country,
                "global_rank": r.global_rank,
                "country_rank": r.country_rank,
                "category_rank": r.category_rank,
                "total_points": r.total_points,
                "rank_change": r.rank_change,
                "total_races": r.total_races,
                "wins": r.wins,
                "podiums": r.podiums,
                "trend": r.trend,
            }
            for r in rows
        ],
        "page": page,
        "page_size": page_size,
    }


@router.get("/leaderboard")
async def leaderboard(
    leaderboard_type: str = Query("global"),
    period: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    query = select(LeaderboardEntry).where(LeaderboardEntry.leaderboard_type == leaderboard_type)
    query = query.order_by(LeaderboardEntry.rank, desc(LeaderboardEntry.score))
    query = query.offset((page - 1) * page_size).limit(page_size)
    rows = await db.fetch_all(query)

    return {
        "success": True,
        "data": [
            {
                "rider_id": str(r.rider_id),
                "score": r.score,
                "rank": r.rank,
                "type": r.leaderboard_type,
            }
            for r in rows
        ],
    }


@router.get("/categories")
async def ranking_categories():
    rows = await db.fetch_all(select(RiderRanking.category).distinct())
    return {"success": True, "data": [r.category for r in rows if r.category]}
