from sqlalchemy import Column, String, Text, Integer, DateTime, ForeignKey
from common_pkg.app.database.base import Base


class LiveStream(Base):
    __tablename__ = "live_streams_social"

    user_id = Column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    title = Column(String(500), nullable=False)
    description = Column(Text, nullable=True)
    stream_key = Column(String(255), unique=True, nullable=False)
    status = Column(String(20), nullable=False, default="live")
    viewer_count = Column(Integer, default=0)
    peak_viewers = Column(Integer, default=0)
    start_time = Column(DateTime, nullable=True)
    end_time = Column(DateTime, nullable=True)
