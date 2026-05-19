from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select

from app.core.database import db
from app.models.user import User
from app.schemas.user import AuthResponse, UserCreate, UserResponse
from app.middleware.auth import auth_middleware, require_auth

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


@router.post("/firebase", response_model=AuthResponse)
async def firebase_auth(token_data: dict):
    firebase_token = token_data.get("token", "")
    if not firebase_token:
        raise HTTPException(status_code=400, detail="Token required")

    firebase_data = await auth_middleware.verify_firebase_token(firebase_token)
    email = firebase_data.get("email", "")
    firebase_uid = firebase_data.get("sub", "")

    if not email:
        raise HTTPException(status_code=400, detail="Email required from Firebase")

    user = await db.fetch_one(select(User).where(User.email == email))
    if not user:
        user = User(
            username=email.split("@")[0] if email else f"user_{firebase_uid[:8]}",
            email=email,
            password_hash="firebase",
            display_name=firebase_data.get("name", ""),
            avatar_url=firebase_data.get("picture", ""),
            role="fan",
        )
        async with db.get_session() as session:
            session.add(user)
            await session.commit()
            await session.refresh(user)

    access_token = await auth_middleware.issue_jwt(user)
    return AuthResponse(access_token=access_token, user=UserResponse.model_validate(user))


@router.get("/me", response_model=UserResponse)
async def get_me(user: User = Depends(require_auth)):
    return UserResponse.model_validate(user)


@router.put("/role", response_model=UserResponse)
async def update_role(role_data: dict, user: User = Depends(require_auth)):
    new_role = role_data.get("role", "")
    if new_role not in ("fan", "rider", "company"):
        raise HTTPException(status_code=400, detail="Invalid role. Must be fan, rider, or company")

    async with db.get_session() as session:
        db_user = await session.get(User, user.id)
        db_user.role = new_role
        await session.commit()
        await session.refresh(db_user)

    return UserResponse.model_validate(db_user)
