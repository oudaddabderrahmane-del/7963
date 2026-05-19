from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from common_pkg.database.session import get_db
from common_pkg.security.rbac import get_current_user, require_roles
from common_pkg.models.user import User as UserModel
from app.services.user_service import (
    get_user,
    update_user,
    list_users,
    search_users,
    follow_user,
    unfollow_user,
    get_followers,
    get_following,
)

router = APIRouter(prefix="/api/v1/users", tags=["users"])


@router.get("/me")
async def get_me(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    user = await get_user(db, current_user["sub"])
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.put("/me")
async def update_me(
    data: dict,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    user = await update_user(db, current_user["sub"], data)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.get("/{user_id}")
async def get_user_profile(
    user_id: str,
    db: AsyncSession = Depends(get_db),
):
    user = await get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.get("/")
async def list_all_users(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: str = Query(None),
    current_user: dict = Depends(require_roles(["admin"])),
    db: AsyncSession = Depends(get_db),
):
    if search:
        return await search_users(db, search, page, page_size)
    return await list_users(db, page, page_size, search)


@router.put("/{user_id}/role")
async def update_user_role(
    user_id: str,
    data: dict,
    current_user: dict = Depends(require_roles(["admin"])),
    db: AsyncSession = Depends(get_db),
):
    user = await get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    updated = await update_user(db, user_id, {"role": data.get("role")})
    return updated


@router.get("/{user_id}/followers")
async def get_user_followers(
    user_id: str,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    return await get_followers(db, user_id, page, page_size)


@router.post("/{user_id}/follow")
async def follow_target(
    user_id: str,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await follow_user(db, current_user["sub"], user_id)
    return {"message": "Followed successfully"}


@router.delete("/{user_id}/follow")
async def unfollow_target(
    user_id: str,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await unfollow_user(db, current_user["sub"], user_id)
    return {"message": "Unfollowed successfully"}


@router.get("/{user_id}/following")
async def get_user_following(
    user_id: str,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    return await get_following(db, user_id, page, page_size)
