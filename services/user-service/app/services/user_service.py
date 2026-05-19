from sqlalchemy import select, or_
from sqlalchemy.ext.asyncio import AsyncSession
from common_pkg.models.user import User
from common_pkg.utils.helpers import paginate


async def get_user(db: AsyncSession, user_id: str) -> User | None:
    result = await db.execute(select(User).where(User.id == user_id, User.is_active == True))
    return result.scalar_one_or_none()


async def update_user(db: AsyncSession, user_id: str, data: dict) -> User | None:
    user = await get_user(db, user_id)
    if not user:
        return None
    for key, value in data.items():
        if hasattr(user, key) and value is not None:
            setattr(user, key, value)
    await db.flush()
    await db.refresh(user)
    return user


async def list_users(
    db: AsyncSession, page: int, page_size: int, search: str | None
) -> dict:
    query = select(User).where(User.is_active == True).order_by(User.created_at.desc())
    items, total, page, pages = await paginate(query, page, page_size, db)
    return {
        "items": [u.to_dict() for u in items],
        "total": total,
        "page": page,
        "pages": pages,
    }


async def search_users(
    db: AsyncSession, query_str: str, page: int, page_size: int
) -> dict:
    query = (
        select(User)
        .where(
            User.is_active == True,
            or_(
                User.username.ilike(f"%{query_str}%"),
                User.display_name.ilike(f"%{query_str}%"),
                User.email.ilike(f"%{query_str}%"),
            ),
        )
        .order_by(User.created_at.desc())
    )
    items, total, page, pages = await paginate(query, page, page_size, db)
    return {
        "items": [u.to_dict() for u in items],
        "total": total,
        "page": page,
        "pages": pages,
    }


async def follow_user(db: AsyncSession, follower_id: str, target_id: str):
    from app.models.user_profile import Followers

    if follower_id == target_id:
        return
    existing = await db.execute(
        select(Followers).where(
            Followers.follower_id == follower_id,
            Followers.following_id == target_id,
        )
    )
    if existing.scalar_one_or_none():
        return
    f = Followers(follower_id=follower_id, following_id=target_id)
    db.add(f)
    await db.flush()


async def unfollow_user(db: AsyncSession, follower_id: str, target_id: str):
    from app.models.user_profile import Followers

    result = await db.execute(
        select(Followers).where(
            Followers.follower_id == follower_id,
            Followers.following_id == target_id,
        )
    )
    f = result.scalar_one_or_none()
    if f:
        await db.delete(f)
        await db.flush()


async def get_followers(
    db: AsyncSession, user_id: str, page: int, page_size: int
) -> dict:
    from app.models.user_profile import Followers

    query = (
        select(User)
        .join(Followers, Followers.follower_id == User.id)
        .where(Followers.following_id == user_id, User.is_active == True)
        .order_by(Followers.created_at.desc())
    )
    items, total, page, pages = await paginate(query, page, page_size, db)
    return {
        "items": [u.to_dict() for u in items],
        "total": total,
        "page": page,
        "pages": pages,
    }


async def get_following(
    db: AsyncSession, user_id: str, page: int, page_size: int
) -> dict:
    from app.models.user_profile import Followers

    query = (
        select(User)
        .join(Followers, Followers.following_id == User.id)
        .where(Followers.follower_id == user_id, User.is_active == True)
        .order_by(Followers.created_at.desc())
    )
    items, total, page, pages = await paginate(query, page, page_size, db)
    return {
        "items": [u.to_dict() for u in items],
        "total": total,
        "page": page,
        "pages": pages,
    }
