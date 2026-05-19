from datetime import datetime, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_, desc, update, func
from app.models.chat import Conversation, ConversationParticipant, Message, UserStatus, ConversationType, MessageType
from common_pkg.app.models.user import User


AI_ASSISTANT_ID = "ai-assistant"


async def create_conversation(
    db: AsyncSession, user_id: str, target_user_id: str, conv_type: str
) -> Conversation:
    existing = await db.execute(
        select(Conversation).join(
            ConversationParticipant,
            ConversationParticipant.conversation_id == Conversation.id,
        ).where(
            Conversation.type == ConversationType.direct,
            ConversationParticipant.user_id.in_([user_id, target_user_id]),
        ).group_by(Conversation.id).having(
            ConversationParticipant.user_id.count() == 2
        )
    )
    conv = existing.scalar_one_or_none()
    if conv:
        await db.refresh(conv)
        return conv

    conv = Conversation(type=ConversationType.direct)
    db.add(conv)
    await db.flush()

    for uid in (user_id, target_user_id):
        participant = ConversationParticipant(conversation_id=str(conv.id), user_id=uid)
        db.add(participant)
    await db.flush()
    await db.refresh(conv)
    return conv


async def send_message(
    db: AsyncSession,
    conversation_id: str,
    sender_id: str,
    content: str,
    message_type: str = "text",
    media_url: str | None = None,
) -> Message:
    msg = Message(
        conversation_id=conversation_id,
        sender_id=sender_id,
        content=content,
        message_type=MessageType(message_type),
        media_url=media_url,
    )
    db.add(msg)
    await db.flush()
    await db.refresh(msg)

    try:
        from app.config import settings
        import httpx
        async with httpx.AsyncClient(base_url=settings.NOTIFICATION_SERVICE_URL, timeout=5) as client:
            conv_result = await db.execute(
                select(ConversationParticipant).where(
                    ConversationParticipant.conversation_id == conversation_id,
                    ConversationParticipant.user_id != sender_id,
                )
            )
            participants = conv_result.scalars().all()
            for p in participants:
                await client.post("/api/v1/notifications/send", json={
                    "user_id": p.user_id,
                    "event_type": "chat_message",
                    "title": "New message",
                    "body": content[:100],
                    "priority": "medium",
                })
    except Exception:
        pass

    return msg


async def create_group(
    db: AsyncSession, creator_id: str, name: str, member_ids: list[str]
) -> Conversation:
    conv = Conversation(type=ConversationType.group, name=name)
    db.add(conv)
    await db.flush()

    all_ids = list(set([creator_id] + member_ids))
    for uid in all_ids:
        participant = ConversationParticipant(
            conversation_id=str(conv.id),
            user_id=uid,
            is_admin=(uid == creator_id),
        )
        db.add(participant)
    await db.flush()
    await db.refresh(conv)
    return conv


async def add_group_member(
    db: AsyncSession, conversation_id: str, requester_id: str, target_user_id: str
) -> ConversationParticipant:
    result = await db.execute(
        select(ConversationParticipant).where(
            ConversationParticipant.conversation_id == conversation_id,
            ConversationParticipant.user_id == requester_id,
            ConversationParticipant.is_admin == True,
        )
    )
    if not result.scalar_one_or_none():
        raise PermissionError("Only admins can add members")

    participant = ConversationParticipant(
        conversation_id=conversation_id, user_id=target_user_id
    )
    db.add(participant)
    await db.flush()
    await db.refresh(participant)
    return participant


async def get_conversations_for_user(db: AsyncSession, user_id: str) -> list[dict]:
    result = await db.execute(
        select(Conversation).join(
            ConversationParticipant,
            ConversationParticipant.conversation_id == Conversation.id,
        ).where(
            ConversationParticipant.user_id == user_id,
            Conversation.is_active == True,
        ).order_by(desc(Conversation.created_at))
    )
    convs = result.scalars().all()
    output = []
    for conv in convs:
        part_result = await db.execute(
            select(ConversationParticipant).where(
                ConversationParticipant.conversation_id == str(conv.id)
            )
        )
        participants = [str(p.user_id) for p in part_result.scalars().all()]
        msg_result = await db.execute(
            select(Message)
            .where(Message.conversation_id == str(conv.id))
            .order_by(desc(Message.created_at))
            .limit(1)
        )
        last_msg = msg_result.scalar_one_or_none()
        output.append({
            "id": str(conv.id),
            "type": conv.type.value if hasattr(conv.type, 'value') else conv.type,
            "name": conv.name,
            "participants": participants,
            "last_message": {
                "content": last_msg.content[:100] if last_msg else None,
                "sender_id": str(last_msg.sender_id) if last_msg else None,
                "created_at": last_msg.created_at.isoformat() if last_msg else None,
            } if last_msg else None,
            "created_at": conv.created_at.isoformat(),
        })
    return output


async def get_messages_for_conversation(
    db: AsyncSession, conversation_id: str, page: int = 1, page_size: int = 50
) -> list[dict]:
    result = await db.execute(
        select(Message)
        .where(Message.conversation_id == conversation_id, Message.is_active == True)
        .order_by(desc(Message.created_at))
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    msgs = result.scalars().all()
    return [
        {
            "id": str(m.id),
            "sender_id": str(m.sender_id),
            "content": m.content,
            "message_type": m.message_type.value if hasattr(m.message_type, 'value') else m.message_type,
            "media_url": m.media_url,
            "is_read": m.is_read,
            "is_deleted": m.is_deleted,
            "edited_at": m.edited_at.isoformat() if m.edited_at else None,
            "reply_to_id": str(m.reply_to_id) if m.reply_to_id else None,
            "created_at": m.created_at.isoformat(),
        }
        for m in reversed(msgs)
    ]


async def edit_message(db: AsyncSession, message_id: str, user_id: str, new_content: str) -> Message:
    result = await db.execute(
        select(Message).where(Message.id == message_id, Message.is_active == True)
    )
    msg = result.scalar_one_or_none()
    if not msg:
        raise ValueError("Message not found")
    if str(msg.sender_id) != user_id:
        raise PermissionError("Only the sender can edit this message")
    msg.content = new_content
    msg.edited_at = datetime.now(timezone.utc)
    await db.flush()
    await db.refresh(msg)
    return msg


async def delete_message(db: AsyncSession, message_id: str, user_id: str) -> bool:
    result = await db.execute(
        select(Message).where(Message.id == message_id, Message.is_active == True)
    )
    msg = result.scalar_one_or_none()
    if not msg:
        raise ValueError("Message not found")
    if str(msg.sender_id) != user_id:
        raise PermissionError("Only the sender can delete this message")
    msg.is_deleted = True
    await db.flush()
    return True


async def mark_messages_read(db: AsyncSession, conversation_id: str, user_id: str) -> int:
    result = await db.execute(
        select(func.count(Message.id)).where(
            Message.conversation_id == conversation_id,
            Message.sender_id != user_id,
            Message.is_read == False,
            Message.is_active == True,
        )
    )
    count = result.scalar() or 0

    await db.execute(
        update(Message).where(
            Message.conversation_id == conversation_id,
            Message.sender_id != user_id,
            Message.is_read == False,
            Message.is_active == True,
        ).values(is_read=True)
    )
    await db.flush()
    return count


async def search_users(db: AsyncSession, query: str, current_user_id: str, limit: int = 20) -> list[dict]:
    stmt = (
        select(User, UserStatus)
        .outerjoin(UserStatus, UserStatus.user_id == User.id)
        .where(
            User.is_active == True,
            User.id != current_user_id,
            or_(
                User.display_name.ilike(f"%{query}%"),
                User.username.ilike(f"%{query}%"),
                User.email.ilike(f"%{query}%"),
            ),
        )
        .limit(limit)
    )
    result = await db.execute(stmt)
    rows = result.all()
    output = []
    for user, status in rows:
        output.append({
            "id": str(user.id),
            "name": user.display_name,
            "username": user.username,
            "profile_image": user.avatar_url,
            "role": user.role,
            "is_online": status.is_online if status else False,
            "last_seen": status.last_seen.isoformat() if status and status.last_seen else None,
        })
    return output


async def get_unread_counts(db: AsyncSession, user_id: str) -> list[dict]:
    conv_ids_subq = (
        select(ConversationParticipant.conversation_id)
        .where(ConversationParticipant.user_id == user_id)
    ).subquery()

    result = await db.execute(
        select(
            Message.conversation_id,
            func.count(Message.id),
        ).where(
            Message.conversation_id.in_(conv_ids_subq),
            Message.is_read == False,
            Message.sender_id != user_id,
            Message.is_active == True,
        ).group_by(Message.conversation_id)
    )
    rows = result.all()
    return [{"conversation_id": str(r[0]), "unread_count": r[1]} for r in rows]


async def get_conversation_participants(db: AsyncSession, conversation_id: str) -> list[dict]:
    stmt = (
        select(ConversationParticipant, User, UserStatus)
        .join(User, User.id == ConversationParticipant.user_id)
        .outerjoin(UserStatus, UserStatus.user_id == User.id)
        .where(ConversationParticipant.conversation_id == conversation_id)
    )
    result = await db.execute(stmt)
    rows = result.all()
    output = []
    for cp, user, status in rows:
        output.append({
            "user_id": str(user.id),
            "name": user.display_name,
            "username": user.username,
            "profile_image": user.avatar_url,
            "is_online": status.is_online if status else False,
            "last_seen": status.last_seen.isoformat() if status and status.last_seen else None,
            "is_admin": cp.is_admin or False,
        })
    return output


async def _get_or_create_ai_conversation(db: AsyncSession, user_id: str) -> str:
    existing = await db.execute(
        select(Conversation).join(
            ConversationParticipant,
            ConversationParticipant.conversation_id == Conversation.id,
        ).where(
            Conversation.type == ConversationType.direct,
            Conversation.is_active == True,
            ConversationParticipant.user_id.in_([user_id, AI_ASSISTANT_ID]),
        ).group_by(Conversation.id).having(
            ConversationParticipant.user_id.count() == 2
        )
    )
    conv = existing.scalar_one_or_none()
    if conv:
        return str(conv.id)

    conv = Conversation(type=ConversationType.direct, name="AI Assistant")
    db.add(conv)
    await db.flush()

    for uid in (user_id, AI_ASSISTANT_ID):
        participant = ConversationParticipant(conversation_id=str(conv.id), user_id=uid)
        db.add(participant)
    await db.flush()
    return str(conv.id)


async def ai_chat_message(db: AsyncSession, user_id: str, content: str, conversation_id: str | None = None) -> dict:
    if conversation_id:
        conv_id = conversation_id
    else:
        conv_id = await _get_or_create_ai_conversation(db, user_id)

    user_msg = Message(
        conversation_id=conv_id,
        sender_id=user_id,
        content=content,
        message_type=MessageType.text,
    )
    db.add(user_msg)

    lower = content.lower()
    if "rider" in lower or "scout" in lower or "recruit" in lower:
        response_text = (
            "I can help you scout riders and manage recruitment on 7963! "
            "Use the scouting tools to search for riders by category, view their stats, "
            "and add them to your shortlist. Would you like me to guide you through the recruitment process?"
        )
    elif "video" in lower or "upload" in lower:
        response_text = (
            "Ready to create content? On 7963 you can upload videos, photos, and race highlights. "
            "Make sure your media files meet the format requirements and use the upload tool in the content section. "
            "Need help with video editing or captions?"
        )
    elif "telemetry" in lower or "data" in lower:
        response_text = (
            "Telemetry data is key to performance! You can view lap times, sector splits, "
            "throttle and brake traces, and compare runs session by session. "
            "Head to the telemetry dashboard to analyze your data."
        )
    else:
        response_text = (
            "Welcome to 7963! I'm your AI assistant. I can help you with rider scouting, "
            "content creation, telemetry analysis, and more. Just let me know what you need!"
        )

    ai_msg = Message(
        conversation_id=conv_id,
        sender_id=AI_ASSISTANT_ID,
        content=response_text,
        message_type=MessageType.text,
    )
    db.add(ai_msg)
    await db.flush()
    await db.refresh(ai_msg)

    return {
        "id": str(ai_msg.id),
        "conversation_id": str(ai_msg.conversation_id),
        "sender_id": str(ai_msg.sender_id),
        "content": ai_msg.content,
        "message_type": ai_msg.message_type.value if hasattr(ai_msg.message_type, 'value') else ai_msg.message_type,
        "created_at": ai_msg.created_at.isoformat(),
    }
