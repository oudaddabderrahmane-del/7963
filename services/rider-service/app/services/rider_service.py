from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from common_pkg.utils.helpers import paginate
from app.models.rider import RiderProfile, RiderStat, RiderCV, RiderRanking, LeaderboardEntry


async def create_rider_profile(
    db: AsyncSession, user_id: str, data: dict
) -> RiderProfile:
    profile = RiderProfile(user_id=user_id, **data)
    db.add(profile)
    await db.flush()
    await db.refresh(profile)
    return profile


async def update_rider_profile(
    db: AsyncSession, user_id: str, data: dict
) -> RiderProfile | None:
    result = await db.execute(
        select(RiderProfile).where(RiderProfile.user_id == user_id)
    )
    profile = result.scalar_one_or_none()
    if not profile:
        return None
    for key, value in data.items():
        if hasattr(profile, key) and value is not None:
            setattr(profile, key, value)
    await db.flush()
    await db.refresh(profile)
    return profile


async def get_rider_profile(
    db: AsyncSession, rider_id: str
) -> RiderProfile | None:
    result = await db.execute(
        select(RiderProfile).where(RiderProfile.id == rider_id, RiderProfile.is_active == True)
    )
    return result.scalar_one_or_none()


async def search_riders(
    db: AsyncSession, filters: dict, page: int, page_size: int
) -> dict:
    query = select(RiderProfile).where(RiderProfile.is_active == True)
    for attr, value in filters.items():
        if value:
            query = query.where(
                getattr(RiderProfile, attr).ilike(f"%{value}%")
            )
    query = query.order_by(RiderProfile.ranking_score.desc())
    items, total, page, pages = await paginate(query, page, page_size, db)
    return {
        "items": [r.__dict__ for r in items],
        "total": total,
        "page": page,
        "pages": pages,
    }


async def get_rider_stats(db: AsyncSession, rider_id: str) -> dict | None:
    result = await db.execute(
        select(RiderStat).where(RiderStat.rider_id == rider_id)
    )
    stat = result.scalar_one_or_none()
    if not stat:
        return None
    return {c.name: getattr(stat, c.name) for c in stat.__table__.columns}


async def create_rider_cv(
    db: AsyncSession, rider_id: str, data: dict
) -> RiderCV:
    existing = await get_rider_cv(db, rider_id)
    if existing:
        for key, value in data.items():
            if hasattr(existing, key) and value is not None:
                setattr(existing, key, value)
        await db.flush()
        await db.refresh(existing)
        return existing
    cv = RiderCV(rider_id=rider_id, **data)
    db.add(cv)
    await db.flush()
    await db.refresh(cv)
    return cv


async def get_rider_cv(db: AsyncSession, rider_id: str) -> RiderCV | None:
    result = await db.execute(
        select(RiderCV).where(RiderCV.rider_id == rider_id)
    )
    return result.scalar_one_or_none()


async def get_rankings(
    db: AsyncSession, category: str | None, page: int, page_size: int
) -> dict:
    query = select(RiderRanking).where(RiderRanking.is_active == True)
    if category:
        query = query.where(RiderRanking.category == category)
    query = query.order_by(RiderRanking.rank.asc())
    items, total, page, pages = await paginate(query, page, page_size, db)
    return {
        "items": [r.__dict__ for r in items],
        "total": total,
        "page": page,
        "pages": pages,
    }


async def get_leaderboard(
    db: AsyncSession,
    time_period: str,
    category: str | None,
    page: int,
    page_size: int,
) -> dict:
    query = select(LeaderboardEntry).where(
        LeaderboardEntry.is_active == True,
        LeaderboardEntry.time_period == time_period,
    )
    if category:
        query = query.where(LeaderboardEntry.category == category)
    query = query.order_by(LeaderboardEntry.rank.asc())
    items, total, page, pages = await paginate(query, page, page_size, db)
    return {
        "items": [e.__dict__ for e in items],
        "total": total,
        "page": page,
        "pages": pages,
    }
