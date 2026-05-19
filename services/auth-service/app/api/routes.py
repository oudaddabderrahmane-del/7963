from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from common_pkg.database.session import get_db
from common_pkg.models.user import User
from common_pkg.security.jwt import create_access_token, verify_token
from common_pkg.security.rbac import get_current_user
from app.services.auth_service import (
    hash_password,
    verify_password,
    verify_firebase_token,
    verify_google_token,
)
import redis.asyncio as aioredis
from datetime import timedelta

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    username: str
    display_name: str
    role: str = "fan"


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class FirebaseRequest(BaseModel):
    id_token: str


class GoogleRequest(BaseModel):
    id_token: str


class RefreshRequest(BaseModel):
    refresh_token: str


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str
    password: str


class UpdateProfileRequest(BaseModel):
    display_name: str | None = None
    username: str | None = None
    avatar_url: str | None = None
    bio: str | None = None


async def get_redis():
    from common_pkg.config import settings
    return await aioredis.from_url(settings.REDIS_URL)


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(req: RegisterRequest, db: AsyncSession = Depends(get_db)):
    existing = await db.execute(select(User).where(User.email == req.email))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="Email already registered")

    existing_username = await db.execute(select(User).where(User.username == req.username))
    if existing_username.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="Username already taken")

    user = User(
        email=req.email,
        username=req.username,
        display_name=req.display_name,
        password_hash=hash_password(req.password),
        role=req.role,
    )
    db.add(user)
    await db.flush()
    await db.refresh(user)

    return {"message": "User registered successfully", "user_id": str(user.id)}


@router.post("/login")
async def login(req: LoginRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == req.email))
    user = result.scalar_one_or_none()

    if not user or not user.password_hash or not verify_password(req.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account is disabled")

    access_token = create_access_token(
        data={"user_id": str(user.id), "email": user.email, "role": user.role},
        expires_delta=timedelta(hours=24),
    )

    from datetime import datetime, timezone
    user.last_login = datetime.now(timezone.utc)
    await db.flush()

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": 86400,
    }


@router.post("/firebase")
async def firebase_auth(req: FirebaseRequest, db: AsyncSession = Depends(get_db)):
    firebase_data = await verify_firebase_token(req.id_token)
    firebase_uid = firebase_data.get("uid")
    email = firebase_data.get("email", "")

    result = await db.execute(select(User).where(User.firebase_uid == firebase_uid))
    user = result.scalar_one_or_none()

    if not user:
        user = User(
            email=email or f"{firebase_uid}@firebase.local",
            username=f"firebase_{firebase_uid[:12]}",
            display_name=firebase_data.get("name", "Firebase User"),
            firebase_uid=firebase_uid,
            role="fan",
            is_verified=True,
        )
        db.add(user)
        await db.flush()
        await db.refresh(user)

    access_token = create_access_token(
        data={"user_id": str(user.id), "email": user.email, "role": user.role},
        expires_delta=timedelta(hours=24),
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": 86400,
        "user": user.to_dict(),
    }


@router.post("/google")
async def google_auth(req: GoogleRequest, db: AsyncSession = Depends(get_db)):
    google_data = await verify_google_token(req.id_token)
    email = google_data.get("email", "")

    if not email:
        raise HTTPException(status_code=400, detail="Invalid Google token")

    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()

    if not user:
        username = email.split("@")[0].lower().replace(".", "_")
        user = User(
            email=email,
            username=username,
            display_name=google_data.get("name", username),
            role="fan",
            is_verified=True,
        )
        db.add(user)
        await db.flush()
        await db.refresh(user)

    access_token = create_access_token(
        data={"user_id": str(user.id), "email": user.email, "role": user.role},
        expires_delta=timedelta(hours=24),
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": 86400,
        "user": user.to_dict(),
    }


@router.get("/me")
async def get_me(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(User).where(User.id == current_user["user_id"]))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user.to_dict()


@router.put("/me")
async def update_me(
    req: UpdateProfileRequest,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(User).where(User.id == current_user["user_id"]))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    update_data = req.model_dump(exclude_none=True)
    for key, value in update_data.items():
        setattr(user, key, value)

    await db.flush()
    await db.refresh(user)
    return user.to_dict()


@router.post("/refresh")
async def refresh(req: RefreshRequest):
    try:
        payload = verify_token(req.refresh_token)
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid refresh token")

    new_token = create_access_token(
        data={
            "user_id": payload["user_id"],
            "email": payload["email"],
            "role": payload["role"],
        },
        expires_delta=timedelta(hours=24),
    )

    return {"access_token": new_token, "token_type": "bearer", "expires_in": 86400}


@router.post("/logout")
async def logout(
    current_user: dict = Depends(get_current_user),
):
    redis = await get_redis()
    blacklist_key = f"blacklist:{current_user.get('jti', '')}"
    await redis.setex(blacklist_key, 86400, "true")
    await redis.close()
    return {"message": "Logged out successfully"}


@router.get("/verify-email/{token}")
async def verify_email(token: str, db: AsyncSession = Depends(get_db)):
    try:
        payload = verify_token(token)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid or expired verification token")

    email = payload.get("email")
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.is_verified = True
    await db.flush()
    return {"message": "Email verified successfully"}


@router.post("/forgot-password")
async def forgot_password(req: ForgotPasswordRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == req.email))
    user = result.scalar_one_or_none()
    if not user:
        return {"message": "If the email exists, a reset link has been sent"}

    reset_token = create_access_token(
        data={"email": user.email, "purpose": "reset_password"},
        expires_delta=timedelta(hours=1),
    )

    redis = await get_redis()
    await redis.setex(f"reset_token:{user.email}", 3600, reset_token)
    await redis.close()

    return {"message": "If the email exists, a reset link has been sent"}


@router.post("/reset-password")
async def reset_password(req: ResetPasswordRequest, db: AsyncSession = Depends(get_db)):
    try:
        payload = verify_token(req.token)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid or expired reset token")

    email = payload.get("email")
    if payload.get("purpose") != "reset_password":
        raise HTTPException(status_code=400, detail="Invalid token purpose")

    redis = await get_redis()
    stored_token = await redis.get(f"reset_token:{email}")
    if not stored_token or stored_token.decode() != req.token:
        await redis.close()
        raise HTTPException(status_code=400, detail="Invalid or expired reset token")

    await redis.delete(f"reset_token:{email}")
    await redis.close()

    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.password_hash = hash_password(req.password)
    await db.flush()

    return {"message": "Password reset successfully"}
