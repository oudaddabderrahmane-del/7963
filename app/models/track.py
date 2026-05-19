from sqlalchemy import (Column, Integer, BigInteger, String, Float,
                         Boolean, DateTime, Text, JSON, Index,
                         UniqueConstraint, ForeignKey, Enum,
                         select, func, Numeric, SmallInteger)
from sqlalchemy.dialects.postgresql import UUID, ARRAY, JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.ext.hybrid import hybrid_property
import uuid

from app.core.database import Base


class Track(Base):
    __tablename__ = "tracks"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(200), nullable=False, index=True)
    slug = Column(String(200), unique=True, index=True)
    description = Column(Text)
    country = Column(String(100), index=True)
    state = Column(String(100))
    city = Column(String(100))
    address = Column(String(300))
    latitude = Column(Float)
    longitude = Column(Float)
    elevation_m = Column(Float)
    timezone = Column(String(50))
    length_km = Column(Float, index=True)
    length_mi = Column(Float)
    turns = Column(Integer)
    left_turns = Column(Integer)
    right_turns = Column(Integer)
    elevation_change_m = Column(Float)
    elevation_change_ft = Column(Float)
    longest_straight_m = Column(Float)
    width_m = Column(Float)
    surface_type = Column(String(50), index=True)
    track_type = Column(String(50), index=True)
    configuration = Column(String(100))
    difficulty = Column(String(30), index=True)
    lap_record_time = Column(Float)
    lap_record_driver = Column(String(100))
    lap_record_vehicle = Column(String(200))
    lap_record_year = Column(Integer)
    capacity_seats = Column(Integer)
    has_lighting = Column(Boolean, default=False)
    has_covered_parking = Column(Boolean, default=False)
    has_grandstands = Column(Boolean, default=False)
    has_paddock = Column(Boolean, default=False)
    has_pit_lane = Column(Boolean, default=False)
    has_medical = Column(Boolean, default=False)
    has_fuel_station = Column(Boolean, default=False)
    has_restrooms = Column(Boolean, default=False)
    has_concessions = Column(Boolean, default=False)
    amenities = Column(JSONB)
    image_urls = Column(ARRAY(String))
    video_urls = Column(ARRAY(String))
    track_map_url = Column(String(500))
    website_url = Column(String(500))
    contact_email = Column(String(200))
    contact_phone = Column(String(30))
    tags = Column(ARRAY(String))
    rating = Column(Float, default=0.0)
    review_count = Column(Integer, default=0)
    popularity_score = Column(Integer, default=0, index=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(),
                        onupdate=func.now())

    events = relationship("LiveStream", back_populates="track")

    __table_args__ = (
        Index("idx_tracks_country", "country", "state"),
        Index("idx_tracks_type_difficulty", "track_type", "difficulty"),
        Index("idx_tracks_length", "length_km", "elevation_change_m"),
        Index("idx_tracks_popularity", "popularity_score", "rating"),
        Index("idx_tracks_location", "latitude", "longitude"),
    )

    @hybrid_property
    def full_location(self):
        parts = [self.city, self.state, self.country]
        return ", ".join(p for p in parts if p)

    def to_search_document(self) -> dict:
        return {
            "id": str(self.id),
            "name": self.name,
            "description": self.description or "",
            "country": self.country or "",
            "city": self.city or "",
            "length_km": self.length_km or 0.0,
            "turns": self.turns or 0,
            "elevation_change": self.elevation_change_m or 0.0,
            "surface_type": self.surface_type or "",
            "difficulty": self.difficulty or "",
            "location": {
                "lat": self.latitude or 0.0,
                "lon": self.longitude or 0.0,
            },
            "tags": self.tags or [],
            "rating": self.rating or 0.0,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
