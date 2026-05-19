from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel

from common_pkg.database.session import get_db
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.live_service import LiveService
from app.services.telemetry_service import TelemetryService
from app.services.chat_service import ChatService

router = APIRouter(prefix="/api/v1/live")
live_service = LiveService()
telemetry_service = TelemetryService()
chat_service = ChatService()


class CreateStreamRequest(BaseModel):
    title: str
    description: str | None = None
    category: str | None = None
    tags: list[str] | None = None
    is_scheduled: bool = False
    scheduled_start: str | None = None


class UpdateStreamRequest(BaseModel):
    title: str | None = None
    description: str | None = None
    category: str | None = None
    tags: list[str] | None = None
    status: str | None = None


class SendChatRequest(BaseModel):
    text: str


class ModerationCheckRequest(BaseModel):
    text: str


class ReportStreamRequest(BaseModel):
    reason: str | None = None


class TelemetryDataPoint(BaseModel):
    speed: float | None = None
    rpm: float | None = None
    throttle: float | None = None
    brake: float | None = None
    gear: int | None = None
    lateral_g: float | None = None
    recorded_at: str | None = None


@router.get("/streams")
async def list_streams(
    status: str = Query("live"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    return await live_service.list_streams(db, status, page, page_size)


@router.get("/{stream_id}")
async def get_stream(stream_id: str, db: AsyncSession = Depends(get_db)):
    stream = await live_service.get_stream(db, stream_id)
    if not stream:
        raise HTTPException(status_code=404, detail="Stream not found")
    return stream


@router.post("/streams")
async def create_stream(body: CreateStreamRequest, db: AsyncSession = Depends(get_db)):
    return await live_service.create_stream(db, "user_id_placeholder", body.model_dump())


@router.put("/{stream_id}")
async def update_stream(stream_id: str, body: UpdateStreamRequest, db: AsyncSession = Depends(get_db)):
    stream = await live_service.update_stream(db, stream_id, "user_id_placeholder", body.model_dump(exclude_none=True))
    if not stream:
        raise HTTPException(status_code=404, detail="Stream not found")
    return stream


@router.delete("/{stream_id}")
async def end_stream(stream_id: str, db: AsyncSession = Depends(get_db)):
    stream = await live_service.end_stream(db, stream_id, "user_id_placeholder")
    if not stream:
        raise HTTPException(status_code=404, detail="Stream not found")
    return stream


@router.get("/{stream_id}/analytics")
async def get_stream_analytics(stream_id: str, db: AsyncSession = Depends(get_db)):
    return await live_service.get_stream_analytics(db, stream_id)


@router.get("/{stream_id}/chat")
async def get_chat_messages(
    stream_id: str,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
):
    return await chat_service.get_messages(db, stream_id, page, page_size)


@router.post("/{stream_id}/chat")
async def send_chat_message(stream_id: str, body: SendChatRequest, db: AsyncSession = Depends(get_db)):
    message = await chat_service.send_message(db, stream_id, "user_id_placeholder", body.text)
    return message


@router.post("/{stream_id}/moderation/check")
async def moderate_message(stream_id: str, body: ModerationCheckRequest):
    return await chat_service.moderate_message(body.text)


@router.post("/{stream_id}/report")
async def report_stream(stream_id: str, body: ReportStreamRequest, db: AsyncSession = Depends(get_db)):
    return {"success": True, "stream_id": stream_id, "reason": body.reason}


@router.get("/{stream_id}/telemetry")
async def get_telemetry(stream_id: str, since: str | None = Query(None), db: AsyncSession = Depends(get_db)):
    return await telemetry_service.get_telemetry(db, stream_id, since)


@router.post("/{stream_id}/telemetry")
async def push_telemetry(stream_id: str, body: TelemetryDataPoint, db: AsyncSession = Depends(get_db)):
    await telemetry_service.push_telemetry(db, stream_id, body.model_dump(exclude_none=True))
    return {"success": True}


@router.get("/trending")
async def get_trending(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    return await live_service.get_trending_streams(db, page, page_size)


@router.get("/featured")
async def get_featured(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    return await live_service.get_featured_streams(db, page, page_size)
