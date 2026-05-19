from fastapi import APIRouter, Depends, HTTPException, Query
from app.models.user import User
from app.middleware.auth import require_auth
from app.services.live_engine import live_engine

router = APIRouter(prefix="/api/v1/live-engine", tags=["live-engine"])


@router.get("/analytics/{stream_id}")
async def get_live_analytics(stream_id: str):
    analytics = await live_engine.get_viewer_analytics(stream_id)
    return {"success": True, "data": analytics}


@router.get("/heatmap/{stream_id}")
async def get_engagement_heatmap(stream_id: str):
    heatmap = await live_engine.get_engagement_heatmap(stream_id)
    return {"success": True, "data": heatmap}


@router.post("/moderate")
async def moderate_chat(data: dict):
    text = data.get("text", "")
    result = await live_engine.moderate_chat_message(text)
    return {"success": True, "data": result}


@router.get("/telemetry-overlay/{stream_id}")
async def get_telemetry_overlay(stream_id: str, rider_id: str = Query(...)):
    overlay = await live_engine.get_telemetry_overlay(stream_id, rider_id)
    return {"success": True, "data": overlay}


@router.get("/boost/{stream_id}")
async def get_live_boost(stream_id: str):
    boost = await live_engine.get_live_ranking_boost(stream_id)
    return {"success": True, "data": {"boost_factor": boost}}
