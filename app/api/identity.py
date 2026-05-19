from fastapi import APIRouter, Depends, HTTPException, Query
from app.models.user import User
from app.middleware.auth import require_auth
from app.services.identity_graph import identity_graph_service
from app.services.recommendation import global_recommender

router = APIRouter(prefix="/api/v1/identity", tags=["identity"])


@router.get("/graph")
async def get_identity_graph(user: User = Depends(require_auth)):
    snapshot = await identity_graph_service.get_graph_snapshot(str(user.id))
    return {"success": True, "data": snapshot}


@router.post("/track")
async def track_event(data: dict, user: User = Depends(require_auth)):
    event_type = data.get("event_type", "")
    event_category = data.get("event_category", "general")
    target_id = data.get("target_id")
    target_type = data.get("target_type")
    event_value = data.get("event_value", 1.0)
    session_id = data.get("session_id")

    if not event_type:
        raise HTTPException(status_code=400, detail="event_type required")

    await identity_graph_service.track_event(
        str(user.id), event_type, event_category,
        target_id=target_id, target_type=target_type,
        event_value=event_value, session_id=session_id,
        metadata_json=data.get("metadata"),
    )
    return {"success": True, "message": "Event tracked"}


@router.get("/recommendations")
async def get_personalized_recommendations(
    top_k: int = Query(20, ge=1, le=100),
    user: User = Depends(require_auth),
):
    results = await global_recommender.get_personalized_recommendations(str(user.id), top_k)
    return {"success": True, "data": results}
