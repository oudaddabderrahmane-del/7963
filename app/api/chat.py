from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, desc, or_, func

from app.core.database import db
from app.models.user import User
from app.models.chat import Conversation, ConversationParticipant, Message
from app.middleware.auth import require_auth

router = APIRouter(prefix="/api/v1/chat", tags=["chat"])


@router.get("/conversations")
async def list_conversations(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), user: User = Depends(require_auth)):
    query = (
        select(Conversation)
        .join(ConversationParticipant)
        .where(ConversationParticipant.user_id == user.id)
        .order_by(desc(Conversation.updated_at))
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    rows = await db.fetch_all(query)
    return {
        "success": True,
        "data": [
            {
                "id": str(r.id),
                "title": r.title,
                "is_group": r.is_group,
                "updated_at": r.updated_at.isoformat() if r.updated_at else None,
            }
            for r in rows
        ],
    }


@router.post("/conversations")
async def create_conversation(data: dict, user: User = Depends(require_auth)):
    participant_ids = data.get("participant_ids", [])
    title = data.get("title", "")
    if not participant_ids:
        raise HTTPException(status_code=400, detail="At least one participant required")

    all_ids = list(set([str(user.id)] + participant_ids))
    conv = Conversation(title=title, is_group=len(all_ids) > 2)
    async with db.get_session() as session:
        session.add(conv)
        await session.flush()
        for uid in all_ids:
            session.add(ConversationParticipant(conversation_id=conv.id, user_id=uid))
        await session.commit()
        await session.refresh(conv)

    return {"success": True, "data": {"id": str(conv.id), "title": conv.title}}


@router.get("/conversations/{conv_id}/messages")
async def get_messages(conv_id: str, page: int = Query(1, ge=1), page_size: int = Query(50, ge=1, le=200), user: User = Depends(require_auth)):
    query = (
        select(Message)
        .where(Message.conversation_id == conv_id, Message.is_deleted == False)
        .order_by(desc(Message.created_at))
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    rows = await db.fetch_all(query)
    return {
        "success": True,
        "data": [
            {
                "id": str(r.id),
                "sender_id": str(r.sender_id),
                "content": r.content,
                "message_type": r.message_type,
                "media_url": r.media_url,
                "is_read": r.is_read,
                "created_at": r.created_at.isoformat() if r.created_at else None,
            }
            for r in rows
        ],
    }


@router.post("/conversations/{conv_id}/messages")
async def send_message(conv_id: str, data: dict, user: User = Depends(require_auth)):
    content = data.get("content", "")
    message_type = data.get("message_type", "text")
    media_url = data.get("media_url")

    if not content and not media_url:
        raise HTTPException(status_code=400, detail="Content or media_url required")

    msg = Message(
        conversation_id=conv_id,
        sender_id=user.id,
        content=content,
        message_type=message_type,
        media_url=media_url,
    )
    async with db.get_session() as session:
        session.add(msg)
        conv = await session.get(Conversation, conv_id)
        if conv:
            conv.updated_at = func.now()
        await session.commit()
        await session.refresh(msg)

    return {
        "success": True,
        "data": {
            "id": str(msg.id),
            "sender_id": str(msg.sender_id),
            "content": msg.content,
            "message_type": msg.message_type,
            "created_at": msg.created_at.isoformat() if msg.created_at else None,
        },
    }
