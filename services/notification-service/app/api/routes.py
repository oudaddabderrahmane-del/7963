from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel

from common_pkg.database.session import get_db
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.notification_service import NotificationService

router = APIRouter(prefix="/api/v1/notifications")
notification_service = NotificationService()


class SendNotificationRequest(BaseModel):
    user_id: str
    event_type: str
    title: str
    body: str | None = None
    priority: str = "medium"
    action_url: str | None = None
    data: dict | None = None


class BroadcastRequest(BaseModel):
    event_type: str
    title: str
    body: str | None = None
    priority: str = "medium"


class UpdatePreferencesRequest(BaseModel):
    email: bool | None = None
    push: bool | None = None
    in_app: bool | None = None
    digest: str | None = None
    quiet_hours: dict | None = None


@router.get("/")
async def get_notifications(
    unread_only: bool = Query(False),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    return await notification_service.get_notifications(db, "user_id_placeholder", page, page_size, unread_only)


@router.get("/unread-count")
async def get_unread_count(db: AsyncSession = Depends(get_db)):
    count = await notification_service.get_unread_count(db, "user_id_placeholder")
    return {"count": count}


@router.post("/{notification_id}/read")
async def mark_read(notification_id: str, db: AsyncSession = Depends(get_db)):
    success = await notification_service.mark_read(db, notification_id, "user_id_placeholder")
    if not success:
        raise HTTPException(status_code=404, detail="Notification not found")
    return {"success": True}


@router.post("/read-all")
async def mark_all_read(db: AsyncSession = Depends(get_db)):
    count = await notification_service.mark_all_read(db, "user_id_placeholder")
    return {"success": True, "count": count}


@router.delete("/{notification_id}")
async def delete_notification(notification_id: str, db: AsyncSession = Depends(get_db)):
    success = await notification_service.delete_notification(db, notification_id, "user_id_placeholder")
    if not success:
        raise HTTPException(status_code=404, detail="Notification not found")
    return {"success": True}


@router.put("/preferences")
async def update_preferences(body: UpdatePreferencesRequest, db: AsyncSession = Depends(get_db)):
    prefs = await notification_service.update_preferences(db, "user_id_placeholder", body.model_dump(exclude_none=True))
    return prefs


@router.get("/preferences")
async def get_preferences(db: AsyncSession = Depends(get_db)):
    prefs = await notification_service.get_preferences(db, "user_id_placeholder")
    return prefs


@router.post("/send")
async def send_notification(body: SendNotificationRequest, db: AsyncSession = Depends(get_db)):
    notification = await notification_service.send_notification(
        db, body.user_id, body.event_type, body.title, body.body,
        body.priority, body.action_url, body.data,
    )
    return notification


@router.post("/broadcast")
async def broadcast_notification(body: BroadcastRequest, db: AsyncSession = Depends(get_db)):
    count = await notification_service.broadcast_notification(
        db, body.event_type, body.title, body.body, body.priority,
    )
    return {"success": True, "count": count}
