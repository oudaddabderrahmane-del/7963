from typing import Optional
from fastapi import APIRouter, HTTPException, Query, Path, WebSocket, WebSocketDisconnect
from sqlalchemy import select, func, and_

from app.core.database import db
from app.core.redis_manager import redis_manager
from app.core.websocket_manager import ws_manager
from app.core.elasticsearch_manager import es_manager
from app.core.pickle_engine import pickle_engine
from app.models.telemetry import Telemetry, TelemetrySession
from app.utils.pagination import PageParams, paginate
from app.utils.serializers import serialize_rows
from app.utils.compression import json_response

router = APIRouter(prefix="/api/v1/telemetry", tags=["telemetry"])


@router.get("/sessions")
async def list_sessions(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    vehicle_id: Optional[str] = None,
    user_id: Optional[str] = None,
    track_id: Optional[str] = None,
):
    query = select(TelemetrySession)
    if vehicle_id:
        query = query.where(TelemetrySession.vehicle_id == vehicle_id)
    if user_id:
        query = query.where(TelemetrySession.user_id == user_id)
    if track_id:
        query = query.where(TelemetrySession.track_id == track_id)
    query = query.order_by(TelemetrySession.start_time.desc())

    result = await db.paginate(query, page=page, page_size=size)
    items = serialize_rows(result["items"])
    return json_response(paginate(items, result["total"], PageParams(page=page, size=size)).to_dict())


@router.get("/sessions/{session_id}")
async def get_session(session_id: str = Path(...)):
    row = await db.fetch_one(
        TelemetrySession.__table__.select().where(TelemetrySession.id == session_id)
    )
    if not row:
        raise HTTPException(status_code=404, detail="Session not found")
    return json_response(serialize_rows([row])[0])


@router.get("/sessions/{session_id}/data")
async def get_session_data(
    session_id: str = Path(...),
    page: int = Query(1, ge=1),
    size: int = Query(500, ge=1, le=5000),
    lap_number: Optional[int] = None,
):
    query = select(Telemetry).where(Telemetry.session_id == session_id)
    if lap_number is not None:
        query = query.where(Telemetry.lap_number == lap_number)
    query = query.order_by(Telemetry.timestamp.asc())

    result = await db.paginate(query, page=page, page_size=size)
    items = serialize_rows(result["items"])
    return json_response({
        "items": items,
        "total": result["total"],
        "page": page,
        "size": size,
    })


@router.get("/sessions/{session_id}/laps")
async def get_session_laps(session_id: str = Path(...)):
    rows = await db.fetch_all(
        select(
            Telemetry.lap_number,
            func.min(Telemetry.lap_time_seconds).label("best_lap_time"),
            func.avg(Telemetry.speed_mph).label("avg_speed"),
            func.max(Telemetry.speed_mph).label("max_speed"),
            func.count().label("data_points"),
        ).where(
            Telemetry.session_id == session_id,
            Telemetry.lap_number.isnot(None)
        ).group_by(Telemetry.lap_number)
        .order_by(Telemetry.lap_number)
    )
    return json_response(serialize_rows(rows))


@router.websocket("/stream/{session_id}")
async def telemetry_websocket(websocket: WebSocket, session_id: str):
    await ws_manager.handle_client(
        websocket, f"telemetry:{session_id}",
        channels=[f"telemetry:{session_id}"]
    )
