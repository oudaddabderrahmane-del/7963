from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from common_pkg.app.database.session import get_db
from common_pkg.app.security.rbac import get_current_user, optional_current_user
from common_pkg.app.models.user import User
from common_pkg.app.utils.helpers import paginate
from app.services.profile_service import get_or_create_profile, update_profile, upload_profile_image
from app.models.profile import UserProfile

router = APIRouter(prefix="/api/v1/profile", tags=["profile"])


@router.get("/me")
async def get_my_profile(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    profile = await get_or_create_profile(db, user)
    return {"success": True, "data": profile}


@router.get("/{user_id}")
async def get_public_profile(
    user_id: str,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(UserProfile).where(UserProfile.user_id == user_id, UserProfile.is_active == True)
    )
    profile = result.scalar_one_or_none()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    return {"success": True, "data": profile}


@router.put("/update")
async def update_my_profile(
    data: dict,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    profile = await update_profile(db, str(user.id), data)
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    return {"success": True, "data": profile}


@router.post("/upload-image")
async def upload_profile_image_endpoint(
    file: UploadFile = File(...),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    url = await upload_profile_image(str(user.id), file)
    prof = await get_or_create_profile(db, user)
    prof.profile_image = url
    await db.flush()
    return {"success": True, "data": {"url": url}}


@router.get("/")
async def list_profiles(
    page: int = 1,
    page_size: int = 20,
    role: str | None = None,
    country: str | None = None,
    db: AsyncSession = Depends(get_db),
):
    query = select(UserProfile).where(UserProfile.is_active == True)
    if role:
        query = query.where(UserProfile.role == role)
    if country:
        query = query.where(UserProfile.country == country)
    query = query.order_by(UserProfile.followers_count.desc())
    items, total, page, pages = await paginate(query, page, page_size, db)
    return {"success": True, "data": items, "total": total, "page": page, "pages": pages}
