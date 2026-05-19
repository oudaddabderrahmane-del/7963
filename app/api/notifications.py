from fastapi import APIRouter, Depends, HTTPException, Query
from app.models.user import User
from app.middleware.auth import require_auth
from app.services.notification_engine import notification_engine

router = APIRouter(prefix="/api/v1/notifications", tags=["notifications"])


@router.get("/")
async def get_notifications(
    unread_only: bool = Query(False),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    user: User = Depends(require_auth),
):
    result = await notification_engine.get_notifications(str(user.id), page, page_size, unread_only)
    return {"success": True, **result}


@router.get("/unread-count")
async def unread_count(user: User = Depends(require_auth)):
    count = await notification_engine.get_unread_count(str(user.id))
    return {"success": True, "data": {"count": count}}


@router.post("/{notification_id}/read")
async def mark_read(notification_id: str, user: User = Depends(require_auth)):
    ok = await notification_engine.mark_read(str(user.id), notification_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Notification not found")
    return {"success": True}


@router.post("/read-all")
async def mark_all_read(user: User = Depends(require_auth)):
    await notification_engine.mark_all_read(str(user.id))
    return {"success": True}
