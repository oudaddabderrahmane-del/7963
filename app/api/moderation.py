from fastapi import APIRouter, Depends, HTTPException, Query
from app.models.user import User
from app.middleware.auth import require_auth, require_role
from app.services.moderation_engine import moderation_engine

router = APIRouter(prefix="/api/v1/moderation", tags=["moderation"])


@router.post("/check")
async def moderate_content(data: dict, user: User = Depends(require_auth)):
    content_text = data.get("text", "")
    content_id = data.get("content_id", f"manual_{user.id}")
    content_type = data.get("content_type", "comment")
    if not content_text:
        raise HTTPException(status_code=400, detail="text required")
    result = await moderation_engine.moderate_content(
        content_text, content_id, content_type, str(user.id)
    )
    return {"success": True, "data": result}


@router.post("/check/message")
async def moderate_message(data: dict):
    text = data.get("text", "")
    result = await moderation_engine.moderate_chat_message(text)
    return {"success": True, "data": result}


@router.post("/report")
async def report_content(data: dict, user: User = Depends(require_auth)):
    target_id = data.get("target_id", "")
    target_type = data.get("target_type", "")
    report_type = data.get("report_type", "other")
    reason = data.get("reason")
    target_user_id = data.get("target_user_id")
    if not target_id or not target_type:
        raise HTTPException(status_code=400, detail="target_id and target_type required")
    report = await moderation_engine.report_content(
        str(user.id), target_id, target_type, target_user_id, report_type, reason
    )
    return {"success": True, "data": {"id": str(report.id)}}


@router.get("/queue")
async def moderation_queue(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    user: User = Depends(require_role("admin")),
):
    result = await moderation_engine.get_moderation_queue(page, page_size)
    return {"success": True, **result}
