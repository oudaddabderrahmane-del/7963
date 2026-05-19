import httpx
from passlib.context import CryptContext
from common_pkg.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(password: str, hash: str) -> bool:
    return pwd_context.verify(password, hash)


async def create_user(db, email: str, username: str, display_name: str, password: str, role: str = "fan"):
    from common_pkg.models.user import User

    user = User(
        email=email,
        username=username,
        display_name=display_name,
        password_hash=hash_password(password),
        role=role,
    )
    db.add(user)
    await db.flush()
    await db.refresh(user)
    return user


async def authenticate_user(db, email: str, password: str):
    from sqlalchemy import select
    from common_pkg.models.user import User

    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()

    if not user or not user.password_hash:
        return None

    if not verify_password(password, user.password_hash):
        return None

    return user


async def verify_firebase_token(id_token: str) -> dict:
    try:
        import firebase_admin
        from firebase_admin import auth, credentials
        from common_pkg.config import settings

        if not firebase_admin._apps:
            if settings.FIREBASE_CREDENTIALS_PATH:
                cred = credentials.Certificate(settings.FIREBASE_CREDENTIALS_PATH)
                firebase_admin.initialize_app(cred)
            else:
                firebase_admin.initialize_app()

        decoded = auth.verify_id_token(id_token)
        return decoded
    except Exception:
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                "https://identitytoolkit.googleapis.com/v1/accounts:lookup",
                params={"key": settings.FIREBASE_PROJECT_ID},
                json={"idToken": id_token},
            )
            if resp.status_code != 200:
                raise ValueError("Invalid Firebase token")
            data = resp.json()
            users = data.get("users", [])
            if not users:
                raise ValueError("No user found in Firebase token")
            return users[0]


async def verify_google_token(id_token: str) -> dict:
    async with httpx.AsyncClient() as client:
        resp = await client.get(
            "https://oauth2.googleapis.com/tokeninfo",
            params={"id_token": id_token},
        )
        if resp.status_code != 200:
            raise ValueError("Invalid Google token")
        return resp.json()
