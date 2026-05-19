from fastapi import UploadFile
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from common_pkg.app.models.user import User
from app.models.profile import UserProfile


async def get_or_create_profile(db: AsyncSession, user: User) -> UserProfile:
    result = await db.execute(
        select(UserProfile).where(UserProfile.user_id == str(user.id))
    )
    profile = result.scalar_one_or_none()
    if not profile:
        profile = UserProfile(
            user_id=str(user.id),
            name=user.display_name or user.username or "User",
            username=user.username or f"user_{user.id[:8]}",
            role=user.role,
        )
        db.add(profile)
        await db.flush()
        await db.refresh(profile)
    return profile


async def update_profile(db: AsyncSession, user_id: str, data: dict) -> UserProfile | None:
    result = await db.execute(
        select(UserProfile).where(UserProfile.user_id == user_id)
    )
    profile = result.scalar_one_or_none()
    if not profile:
        return None
    for key in ("name", "username", "bio", "country", "profile_image", "cover_image"):
        if key in data:
            setattr(profile, key, data[key])
    await db.flush()
    await db.refresh(profile)
    return profile


async def upload_profile_image(user_id: str, file: UploadFile) -> str:
    import httpx
    from app.config import settings
    async with httpx.AsyncClient(base_url=settings.MEDIA_SERVICE_URL, timeout=30) as client:
        files = {"file": (file.filename, await file.read(), file.content_type)}
        resp = await client.post("/api/v1/media/upload", data={"content_type": "image"}, files=files)
        resp.raise_for_status()
        data = resp.json()
        return data["data"]["url"]
