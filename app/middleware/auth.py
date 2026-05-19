import logging
import time
from typing import Any, Callable, Optional
from uuid import UUID

import jwt
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select

from app.config import settings
from app.core.database import db
from app.models.user import User

logger = logging.getLogger("7963.auth")

security = HTTPBearer(auto_error=False)


class AuthMiddleware:
    def __init__(self):
        self._firebase_public_keys: dict[str, Any] | None = None
        self._last_key_fetch: float = 0
        self._key_cache_ttl: int = 3600

    async def verify_firebase_token(self, token: str) -> dict[str, Any]:
        import requests
        try:
            unverified = jwt.decode(token, options={"verify_signature": False})
            kid = unverified.get("kid", "")
            alg = unverified.get("alg", "RS256")

            if not self._firebase_public_keys or time.time() - self._last_key_fetch > self._key_cache_ttl:
                resp = requests.get("https://www.googleapis.com/robot/v1/metadata/x509/securetoken@system.gserviceaccount.com", timeout=10)
                resp.raise_for_status()
                self._firebase_public_keys = resp.json()
                self._last_key_fetch = time.time()

            public_key = self._firebase_public_keys.get(kid)
            if not public_key:
                raise HTTPException(status_code=401, detail="Invalid Firebase token key ID")

            decoded = jwt.decode(
                token,
                public_key,
                algorithms=[alg],
                audience=settings.firebase_project_id,
                issuer=f"https://securetoken.google.com/{settings.firebase_project_id}",
            )
            return decoded
        except jwt.ExpiredSignatureError:
            raise HTTPException(status_code=401, detail="Firebase token expired")
        except jwt.InvalidTokenError as e:
            raise HTTPException(status_code=401, detail=f"Invalid Firebase token: {e}")
        except Exception as e:
            logger.warning(f"Firebase token verification failed: {e}")
            raise HTTPException(status_code=401, detail="Authentication failed")

    async def issue_jwt(self, user: User) -> str:
        payload = {
            "sub": str(user.id),
            "email": user.email,
            "role": user.role,
            "iat": int(time.time()),
            "exp": int(time.time()) + 86400 * 7,
        }
        return jwt.encode(payload, settings.secret_key, algorithm="HS256")

    async def get_current_user(self, credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)) -> User:
        if not credentials:
            raise HTTPException(status_code=401, detail="Not authenticated")

        token = credentials.credentials

        try:
            payload = jwt.decode(token, settings.secret_key, algorithms=["HS256"])
            user_id = payload.get("sub")
            if not user_id:
                raise HTTPException(status_code=401, detail="Invalid token payload")
        except jwt.ExpiredSignatureError:
            raise HTTPException(status_code=401, detail="Token expired")
        except jwt.InvalidTokenError:
            firebase_data = await self.verify_firebase_token(token)
            email = firebase_data.get("email", "")
            firebase_uid = firebase_data.get("sub", "")

            user = await db.fetch_one(
                select(User).where(User.email == email)
            )
            if not user:
                user = User(
                    username=email.split("@")[0] if email else f"user_{firebase_uid[:8]}",
                    email=email,
                    password_hash="firebase",
                    display_name=firebase_data.get("name", ""),
                    avatar_url=firebase_data.get("picture", ""),
                    role="fan",
                )
                from app.core.database import Base
                async with db.get_session() as session:
                    session.add(user)
                    await session.commit()
                    await session.refresh(user)
                    return user

            return user

        user = await db.fetch_one(
            select(User).where(User.id == user_id)
        )
        if not user:
            raise HTTPException(status_code=401, detail="User not found")
        return user


auth_middleware = AuthMiddleware()


async def require_auth(user: User = Depends(auth_middleware.get_current_user)) -> User:
    return user


async def require_role(*roles: str) -> Callable:
    async def role_checker(user: User = Depends(require_auth)) -> User:
        if user.role not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Requires one of roles: {', '.join(roles)}",
            )
        return user
    return role_checker


async def optional_auth(credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)) -> Optional[User]:
    if not credentials:
        return None
    try:
        return await auth_middleware.get_current_user(credentials)
    except HTTPException:
        return None
