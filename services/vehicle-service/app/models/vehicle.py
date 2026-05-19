import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    Boolean, Column, DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import DeclarativeBase, relationship
from sqlalchemy.sql import func


class Base(DeclarativeBase):
    pass


def utcnow():
    return datetime.now(timezone.utc)


class Manufacturer(Base):
    __tablename__ = "manufacturers"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    slug = Column(String(255), nullable=False, unique=True, index=True)
    logo_url = Column(String(2048))
    country = Column(String(100))
    founded_year = Column(Integer)
    website = Column(String(2048))
    description = Column(Text)
    vehicle_types = Column(JSONB)
    is_verified = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), default=utcnow)

    vehicles = relationship("Vehicle", back_populates="manufacturer", lazy="selectin")


class Vehicle(Base):
    __tablename__ = "vehicles"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    manufacturer_id = Column(UUID(as_uuid=True), ForeignKey("manufacturers.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    slug = Column(String(255), nullable=False, unique=True, index=True)
    year = Column(Integer, nullable=False)
    type = Column(String(30), nullable=False)
    category = Column(String(50))
    engine_type = Column(String(20))
    displacement_cc = Column(Float)
    horsepower = Column(Float)
    torque = Column(Float)
    weight_kg = Column(Float)
    top_speed = Column(Float)
    acceleration_0_100 = Column(Float)
    price_range_min = Column(Float)
    price_range_max = Column(Float)
    description = Column(Text)
    image_url = Column(String(2048))
    gallery_urls = Column(JSONB)
    specs = Column(JSONB)
    is_electric = Column(Boolean, default=False)
    is_verified = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), default=utcnow)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=utcnow, default=utcnow)

    manufacturer = relationship("Manufacturer", back_populates="vehicles")
    variants = relationship("VehicleVariant", back_populates="vehicle", lazy="selectin")
    lap_times = relationship("LapTime", back_populates="vehicle", lazy="selectin")
    telemetry_sessions = relationship("TelemetrySession", back_populates="vehicle", lazy="selectin")


class VehicleVariant(Base):
    __tablename__ = "vehicle_variants"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    vehicle_id = Column(UUID(as_uuid=True), ForeignKey("vehicles.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    year = Column(Integer)
    engine_config = Column(String(255))
    horsepower = Column(Float)
    torque = Column(Float)
    weight = Column(Float)
    top_speed = Column(Float)
    acceleration = Column(Float)
    price = Column(Float)
    is_available = Column(Boolean, default=True)

    vehicle = relationship("Vehicle", back_populates="variants")


class Track(Base):
    __tablename__ = "tracks"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    slug = Column(String(255), nullable=False, unique=True, index=True)
    location = Column(String(255))
    city = Column(String(100))
    country = Column(String(100))
    type = Column(String(30), nullable=False)
    length_km = Column(Float)
    turns = Column(Integer)
    elevation_change = Column(Float)
    surface_type = Column(String(50))
    description = Column(Text)
    image_url = Column(String(2048))
    lap_record = Column(Float)
    lap_record_vehicle = Column(String(255))
    lap_record_driver = Column(String(255))
    lap_record_year = Column(Integer)
    website = Column(String(2048))
    created_at = Column(DateTime(timezone=True), server_default=func.now(), default=utcnow)

    lap_times = relationship("LapTime", back_populates="track", lazy="selectin")
    telemetry_sessions = relationship("TelemetrySession", back_populates="track", lazy="selectin")


class LapTime(Base):
    __tablename__ = "lap_times"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    vehicle_id = Column(UUID(as_uuid=True), ForeignKey("vehicles.id", ondelete="CASCADE"), nullable=False, index=True)
    track_id = Column(UUID(as_uuid=True), ForeignKey("tracks.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    time_seconds = Column(Float, nullable=False)
    date = Column(DateTime(timezone=True), server_default=func.now(), default=utcnow)
    conditions = Column(String(20), default="dry")
    vehicle_config = Column(JSONB)
    notes = Column(Text)
    is_verified = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), default=utcnow)

    vehicle = relationship("Vehicle", back_populates="lap_times")
    track = relationship("Track", back_populates="lap_times")


class TelemetrySession(Base):
    __tablename__ = "telemetry_sessions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    vehicle_id = Column(UUID(as_uuid=True), ForeignKey("vehicles.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    track_id = Column(UUID(as_uuid=True), ForeignKey("tracks.id", ondelete="CASCADE"), nullable=False, index=True)
    start_time = Column(DateTime(timezone=True), nullable=False)
    end_time = Column(DateTime(timezone=True))
    duration_seconds = Column(Float)
    max_speed = Column(Float)
    avg_speed = Column(Float)
    max_rpm = Column(Float)
    avg_rpm = Column(Float)
    max_g_force = Column(Float)
    distance_km = Column(Float)
    fuel_used = Column(Float)
    data_points_url = Column(String(2048))
    created_at = Column(DateTime(timezone=True), server_default=func.now(), default=utcnow)

    vehicle = relationship("Vehicle", back_populates="telemetry_sessions")
    track = relationship("Track", back_populates="telemetry_sessions")


class BuildSetup(Base):
    __tablename__ = "build_setups"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    vehicle_id = Column(UUID(as_uuid=True), ForeignKey("vehicles.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    category = Column(String(30), nullable=False)
    parts = Column(JSONB)
    total_cost = Column(Float)
    horsepower_gain = Column(Float)
    weight_change = Column(Float)
    image_url = Column(String(2048))
    is_public = Column(Boolean, default=True)
    like_count = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), default=utcnow)


class GarageCollection(Base):
    __tablename__ = "garage_collections"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    is_public = Column(Boolean, default=True)
    vehicles = Column(JSONB)
    cover_url = Column(String(2048))
    created_at = Column(DateTime(timezone=True), server_default=func.now(), default=utcnow)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=utcnow, default=utcnow)
