from fastapi import APIRouter
from .auth import router as auth_router
from .users import router as users_router
from .posts import router as posts_router
from .vehicles import router as vehicles_router, brands_router, tracks_router
from .products import router as products_router
from .livestreams import router as livestreams_router
from .videos import router as videos_router
from .admin import router as admin_router
from .health import router as health_router

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(health_router)
api_router.include_router(auth_router)
api_router.include_router(users_router)
api_router.include_router(posts_router)
api_router.include_router(vehicles_router)
api_router.include_router(brands_router)
api_router.include_router(tracks_router)
api_router.include_router(products_router)
api_router.include_router(livestreams_router)
api_router.include_router(videos_router)
api_router.include_router(admin_router)

__all__ = ["api_router"]
