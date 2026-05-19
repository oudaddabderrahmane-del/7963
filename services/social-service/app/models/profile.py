from sqlalchemy import Column, String, Text, Boolean, Integer, ForeignKey
from sqlalchemy.orm import relationship
from common_pkg.app.database.base import Base


class UserProfile(Base):
    __tablename__ = "user_profiles"

    user_id = Column(String(36), ForeignKey("users.id"), unique=True, nullable=False, index=True)
    name = Column(String(255), nullable=False)
    username = Column(String(100), unique=True, nullable=False, index=True)
    profile_image = Column(Text, nullable=True)
    cover_image = Column(Text, nullable=True)
    bio = Column(Text, nullable=True)
    role = Column(String(20), nullable=False, default="fan")
    country = Column(String(100), nullable=True)
    is_verified = Column(Boolean, default=False)

    followers_count = Column(Integer, default=0)
    following_count = Column(Integer, default=0)
