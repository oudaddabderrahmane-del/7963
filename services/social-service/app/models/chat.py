from sqlalchemy import Column, String, Text, Boolean, DateTime, ForeignKey, Enum as SAEnum
from common_pkg.app.database.base import Base
import enum


class ConversationType(str, enum.Enum):
    direct = "direct"
    group = "group"


class MessageType(str, enum.Enum):
    text = "text"
    image = "image"
    video = "video"
    file = "file"
    voice = "voice"


class Conversation(Base):
    __tablename__ = "conversations"

    type = Column(SAEnum(ConversationType), nullable=False, default=ConversationType.direct)
    name = Column(String(255), nullable=True)


class ConversationParticipant(Base):
    __tablename__ = "conversation_participants"

    conversation_id = Column(String(36), ForeignKey("conversations.id"), nullable=False, index=True)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    is_admin = Column(Boolean, default=False)
    joined_at = Column(DateTime, nullable=True)


class Message(Base):
    __tablename__ = "messages"

    conversation_id = Column(String(36), ForeignKey("conversations.id"), nullable=False, index=True)
    sender_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    content = Column(Text, nullable=False)
    media_url = Column(Text, nullable=True)
    message_type = Column(SAEnum(MessageType), nullable=False, default=MessageType.text)
    is_read = Column(Boolean, default=False)
    is_deleted = Column(Boolean, default=False)
    edited_at = Column(DateTime, nullable=True)
    reply_to_id = Column(String(36), ForeignKey("messages.id"), nullable=True, index=True)


class UserStatus(Base):
    __tablename__ = "user_statuses"
    user_id = Column(String(36), ForeignKey("users.id"), primary_key=True)
    is_online = Column(Boolean, default=False)
    last_seen = Column(DateTime, nullable=True)
