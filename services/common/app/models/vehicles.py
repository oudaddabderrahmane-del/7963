from datetime import datetime, timezone
from sqlalchemy import String, Boolean, Text, Integer, Float, ForeignKey, Index, DateTime
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column
from common_pkg.database.base import Base


class Company(Base):
    __tablename__ = "companies"

    name: Mapped[str] = mapped_column(String(255), index=True, nullable=False)
    slug: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    legal_name: Mapped[str | None] = mapped_column(String(500), nullable=True)
    logo_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    cover_image: Mapped[str | None] = mapped_column(Text, nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    country: Mapped[str | None] = mapped_column(String(100), index=True, nullable=True)
    founded_year: Mapped[int | None] = mapped_column(Integer, nullable=True)
    website: Mapped[str | None] = mapped_column(String(500), nullable=True)
    socials_json: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    category: Mapped[str | None] = mapped_column(String(100), index=True, nullable=True)
    subcategory: Mapped[str | None] = mapped_column(String(100), nullable=True)
    verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    brand_colors_json: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    import_source: Mapped[str | None] = mapped_column(String(100), nullable=True)
    import_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    last_synced_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    __table_args__ = (
        Index("ix_companies_name_lower", name),
        Index("ix_companies_import_source_id", import_source, import_id),
    )

    def __repr__(self) -> str:
        return f"<Company {self.name} ({self.country})>"

    def to_dict(self) -> dict:
        return {
            "id": str(self.id),
            "name": self.name,
            "slug": self.slug,
            "legal_name": self.legal_name,
            "logo_url": self.logo_url,
            "cover_image": self.cover_image,
            "description": self.description,
            "country": self.country,
            "founded_year": self.founded_year,
            "website": self.website,
            "socials_json": self.socials_json,
            "category": self.category,
            "subcategory": self.subcategory,
            "verified": self.verified,
            "brand_colors_json": self.brand_colors_json,
            "import_source": self.import_source,
            "import_id": self.import_id,
            "last_synced_at": self.last_synced_at.isoformat() if self.last_synced_at else None,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class VehicleModel(Base):
    __tablename__ = "vehicle_models"

    company_id: Mapped[str] = mapped_column(
        ForeignKey("companies.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    model_name: Mapped[str] = mapped_column(String(500), index=True, nullable=False)
    generation: Mapped[str | None] = mapped_column(String(100), nullable=True)
    year_start: Mapped[int | None] = mapped_column(Integer, index=True, nullable=True)
    year_end: Mapped[int | None] = mapped_column(Integer, nullable=True)
    category: Mapped[str | None] = mapped_column(String(100), index=True, nullable=True)
    subcategory: Mapped[str | None] = mapped_column(String(100), nullable=True)
    trim: Mapped[str | None] = mapped_column(String(255), nullable=True)
    body_type: Mapped[str | None] = mapped_column(String(100), nullable=True)
    engine_type: Mapped[str | None] = mapped_column(String(100), nullable=True)
    engine_cc: Mapped[float | None] = mapped_column(Float, nullable=True)
    cylinders: Mapped[int | None] = mapped_column(Integer, nullable=True)
    horsepower: Mapped[int | None] = mapped_column(Integer, index=True, nullable=True)
    torque_nm: Mapped[int | None] = mapped_column(Integer, nullable=True)
    transmission: Mapped[str | None] = mapped_column(String(100), nullable=True)
    drive_type: Mapped[str | None] = mapped_column(String(50), nullable=True)
    weight_kg: Mapped[int | None] = mapped_column(Integer, nullable=True)
    top_speed_kmh: Mapped[int | None] = mapped_column(Integer, nullable=True)
    zero_to_hundred: Mapped[float | None] = mapped_column(Float, nullable=True)
    fuel_type: Mapped[str | None] = mapped_column(String(50), nullable=True)
    battery_capacity: Mapped[float | None] = mapped_column(Float, nullable=True)
    drivetrain: Mapped[str | None] = mapped_column(String(50), nullable=True)
    aero_score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    track_score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    reliability_score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    safety_score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    image_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    gallery_json: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    specs_json: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    import_source: Mapped[str | None] = mapped_column(String(100), nullable=True)
    import_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    last_synced_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    __table_args__ = (
        Index("ix_vehicle_models_company_category", company_id, category),
        Index("ix_vehicle_models_import_source_id", import_source, import_id),
    )

    def __repr__(self) -> str:
        return f"<VehicleModel {self.model_name} ({self.year_start})>"

    def to_dict(self) -> dict:
        return {
            "id": str(self.id),
            "company_id": str(self.company_id),
            "model_name": self.model_name,
            "generation": self.generation,
            "year_start": self.year_start,
            "year_end": self.year_end,
            "category": self.category,
            "subcategory": self.subcategory,
            "trim": self.trim,
            "body_type": self.body_type,
            "engine_type": self.engine_type,
            "engine_cc": self.engine_cc,
            "cylinders": self.cylinders,
            "horsepower": self.horsepower,
            "torque_nm": self.torque_nm,
            "transmission": self.transmission,
            "drive_type": self.drive_type,
            "weight_kg": self.weight_kg,
            "top_speed_kmh": self.top_speed_kmh,
            "zero_to_hundred": self.zero_to_hundred,
            "fuel_type": self.fuel_type,
            "battery_capacity": self.battery_capacity,
            "drivetrain": self.drivetrain,
            "aero_score": self.aero_score,
            "track_score": self.track_score,
            "reliability_score": self.reliability_score,
            "safety_score": self.safety_score,
            "image_url": self.image_url,
            "gallery_json": self.gallery_json,
            "specs_json": self.specs_json,
            "import_source": self.import_source,
            "import_id": self.import_id,
            "last_synced_at": self.last_synced_at.isoformat() if self.last_synced_at else None,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class Track(Base):
    __tablename__ = "tracks"

    name: Mapped[str] = mapped_column(String(255), index=True, nullable=False)
    slug: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    country: Mapped[str | None] = mapped_column(String(100), nullable=True)
    city: Mapped[str | None] = mapped_column(String(255), nullable=True)
    length_km: Mapped[float | None] = mapped_column(Float, nullable=True)
    turns: Mapped[int | None] = mapped_column(Integer, nullable=True)
    elevation_change: Mapped[int | None] = mapped_column(Integer, nullable=True)
    lap_record: Mapped[str | None] = mapped_column(String(100), nullable=True)
    record_holder: Mapped[str | None] = mapped_column(String(255), nullable=True)
    track_type: Mapped[str | None] = mapped_column(String(100), nullable=True)
    difficulty_score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    weather_json: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    image_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    map_3d_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    telemetry_map: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    import_source: Mapped[str | None] = mapped_column(String(100), nullable=True)
    import_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    last_synced_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    __table_args__ = (
        Index("ix_tracks_import_source_id", import_source, import_id),
    )

    def __repr__(self) -> str:
        return f"<Track {self.name} ({self.country})>"

    def to_dict(self) -> dict:
        return {
            "id": str(self.id),
            "name": self.name,
            "slug": self.slug,
            "country": self.country,
            "city": self.city,
            "length_km": self.length_km,
            "turns": self.turns,
            "elevation_change": self.elevation_change,
            "lap_record": self.lap_record,
            "record_holder": self.record_holder,
            "track_type": self.track_type,
            "difficulty_score": self.difficulty_score,
            "weather_json": self.weather_json,
            "image_url": self.image_url,
            "map_3d_url": self.map_3d_url,
            "telemetry_map": self.telemetry_map,
            "import_source": self.import_source,
            "import_id": self.import_id,
            "last_synced_at": self.last_synced_at.isoformat() if self.last_synced_at else None,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
