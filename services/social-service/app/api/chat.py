from datetime import datetime
from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_, desc
from common_pkg.app.database.session import get_db, async_session_maker
from common_pkg.app.security.rbac import get_current_user
from common_pkg.app.models.user import User
from common_pkg.app.utils.helpers import paginate
from app.services.chat_service import (
    create_conversation, send_message, create_group,
    add_group_member, get_conversations_for_user,
    get_messages_for_conversation, edit_message,
    delete_message, mark_messages_read, search_users,
    get_unread_counts, get_conversation_participants,
    ai_chat_message,
)
from app.models.chat import Conversation, ConversationParticipant, UserStatus

router = APIRouter(prefix="/api/v1/chat", tags=["chat"])


@router.post("/create")
async def create_direct_chat(
    data: dict,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    target_user_id = data.get("target_user_id", "")
    if not target_user_id:
        raise HTTPException(status_code=400, detail="target_user_id required")
    conv = await create_conversation(db, str(user.id), target_user_id, "direct")
    return {"success": True, "data": conv}


@router.get("/conversations")
async def list_conversations(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    convs = await get_conversations_for_user(db, str(user.id))
    return {"success": True, "data": convs}


@router.get("/{conversation_id}/messages")
async def get_messages(
    conversation_id: str,
    page: int = 1,
    page_size: int = 50,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    msgs = await get_messages_for_conversation(db, conversation_id, page, page_size)
    return {"success": True, "data": msgs, "page": page}


@router.post("/{conversation_id}/send")
async def send_chat_message(
    conversation_id: str,
    data: dict,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    content = data.get("content", "")
    msg_type = data.get("message_type", "text")
    media_url = data.get("media_url")
    if not content and not media_url:
        raise HTTPException(status_code=400, detail="content or media_url required")
    msg = await send_message(db, conversation_id, str(user.id), content, msg_type, media_url)
    return {"success": True, "data": msg}


@router.post("/group/create")
async def create_group_chat(
    data: dict,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    name = data.get("name", "Group")
    member_ids = data.get("member_ids", [])
    group = await create_group(db, str(user.id), name, member_ids)
    return {"success": True, "data": group}


@router.post("/group/add-member")
async def add_member_to_group(
    data: dict,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    conversation_id = data.get("conversation_id", "")
    target_user_id = data.get("user_id", "")
    if not conversation_id or not target_user_id:
        raise HTTPException(status_code=400, detail="conversation_id and user_id required")
    member = await add_group_member(db, conversation_id, str(user.id), target_user_id)
    return {"success": True, "data": member}


@router.post("/{message_id}/edit")
async def edit_message_endpoint(
    message_id: str,
    data: dict,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    new_content = data.get("content", "")
    if not new_content:
        raise HTTPException(status_code=400, detail="content required")
    try:
        msg = await edit_message(db, message_id, str(user.id), new_content)
        await db.commit()
        return {"success": True, "data": msg}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))


@router.delete("/{message_id}")
async def delete_message_endpoint(
    message_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        result = await delete_message(db, message_id, str(user.id))
        await db.commit()
        return {"success": True, "data": {"deleted": result}}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))


@router.post("/{conversation_id}/read")
async def mark_read_endpoint(
    conversation_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    count = await mark_messages_read(db, conversation_id, str(user.id))
    await db.commit()
    return {"success": True, "data": {"marked_read": count}}


@router.get("/search-users")
async def search_users_endpoint(
    q: str = Query("", min_length=1),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    results = await search_users(db, q, str(user.id))
    return {"success": True, "data": results}


@router.get("/unread")
async def unread_counts(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    counts = await get_unread_counts(db, str(user.id))
    return {"success": True, "data": counts}


@router.get("/{conversation_id}/participants")
async def conversation_participants(
    conversation_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    participants = await get_conversation_participants(db, conversation_id)
    return {"success": True, "data": participants}


@router.get("/user-status/{target_user_id}")
async def user_status(
    target_user_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(UserStatus).where(UserStatus.user_id == target_user_id)
    )
    status = result.scalar_one_or_none()
    if not status:
        return {"success": True, "data": {"user_id": target_user_id, "is_online": False, "last_seen": None}}
    return {
        "success": True,
        "data": {
            "user_id": status.user_id,
            "is_online": status.is_online,
            "last_seen": status.last_seen.isoformat() if status.last_seen else None,
        },
    }


@router.post("/ai-message")
async def ai_message(
    data: dict,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    content = data.get("content", "")
    conversation_id = data.get("conversation_id")
    if not content:
        raise HTTPException(status_code=400, detail="content required")
    result = await ai_chat_message(db, str(user.id), content, conversation_id)
    await db.commit()
    return {"success": True, "data": result}


chat_clients: dict[str, list[WebSocket]] = {}


@router.websocket("/ws/{conversation_id}")
async def chat_websocket(websocket: WebSocket, conversation_id: str):
    await websocket.accept()
    if conversation_id not in chat_clients:
        chat_clients[conversation_id] = []
    chat_clients[conversation_id].append(websocket)
    try:
        while True:
            data = await websocket.receive_json()
            msg_type = data.get("type", "message")
            if msg_type == "typing":
                for client in chat_clients.get(conversation_id, []):
                    if client != websocket:
                        try:
                            await client.send_json({
                                "type": "typing",
                                "user_id": data.get("user_id"),
                            })
                        except Exception:
                            pass
            elif msg_type == "read":
                for client in chat_clients.get(conversation_id, []):
                    if client != websocket:
                        try:
                            await client.send_json({
                                "type": "read",
                                "conversation_id": conversation_id,
                                "user_id": data.get("user_id"),
                            })
                        except Exception:
                            pass
            elif msg_type == "message":
                content = data.get("content", "")
                user_id = data.get("user_id")
                msg_type_val = data.get("message_type", "text")
                media_url = data.get("media_url")
                if not content and not media_url:
                    continue
                async with async_session_maker() as session:
                    msg = await send_message(session, conversation_id, user_id, content, msg_type_val, media_url)
                    await session.commit()
                    msg_id = str(msg.id)
                    timestamp = datetime.utcnow().isoformat()
                for client in chat_clients.get(conversation_id, []):
                    if client != websocket:
                        try:
                            await client.send_json({
                                "type": "message",
                                "conversation_id": conversation_id,
                                "message_id": msg_id,
                                "user_id": user_id,
                                "content": content,
                                "media_url": media_url,
                                "message_type": msg_type_val,
                                "timestamp": timestamp,
                            })
                        except Exception:
                            pass
    except WebSocketDisconnect:
        pass
    finally:
        if conversation_id in chat_clients:
            chat_clients[conversation_id] = [
                c for c in chat_clients[conversation_id] if c != websocket
            ]
            if not chat_clients[conversation_id]:
                del chat_clients[conversation_id]
