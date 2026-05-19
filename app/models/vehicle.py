from sqlalchemy import (Column, Integer, BigInteger, String, Float,
                         Boolean, DateTime, Text, JSON, Index,
                         UniqueConstraint, ForeignKey, Enum,
                         select, func, Numeric, Date, SmallInteger)
from sqlalchemy.dialects.postgresql import UUID, ARRAY, JSONB, TSVECTOR
from sqlalchemy.orm import relationship
from sqlalchemy.ext.hybrid import hybrid_property
import uuid

from app.core.database import Base


class Vehicle(Base):
    __tablename__ = "vehicles"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    make = Column(String(100), nullable=False, index=True)
    model = Column(String(200), nullable=False, index=True)
    year = Column(SmallInteger, nullable=False, index=True)
    trim = Column(String(100))
    body_type = Column(String(50), index=True)
    drivetrain = Column(String(20))
    transmission = Column(String(30))
    engine_type = Column(String(50))
    engine_displacement_cc = Column(Integer)
    engine_displacement_l = Column(Float)
    cylinders = Column(SmallInteger)
    horsepower = Column(Integer, index=True)
    torque_ft_lb = Column(Integer)
    fuel_type = Column(String(30))
    mpg_city = Column(Float)
    mpg_highway = Column(Float)
    fuel_tank_capacity_gal = Column(Float)
    range_miles = Column(Integer)
    zero_to_sixty = Column(Float)
    top_speed_mph = Column(Integer)
    weight_lbs = Column(Integer)
    length_in = Column(Float)
    width_in = Column(Float)
    height_in = Column(Float)
    wheelbase_in = Column(Float)
    ground_clearance_in = Column(Float)
    cargo_volume_cu_ft = Column(Float)
    seating_capacity = Column(SmallInteger)
    doors = Column(SmallInteger)
    towing_capacity_lbs = Column(Integer)
    msrp = Column(Numeric(12, 2), index=True)
    invoice_price = Column(Numeric(12, 2))
    used_price_range = Column(JSONB)
    trim_levels = Column(ARRAY(String))
    colors_exterior = Column(ARRAY(String))
    colors_interior = Column(ARRAY(String))
    safety_rating = Column(String(5))
    fuel_economy_rating = Column(String(5))
    features = Column(JSONB)
    specifications = Column(JSONB)
    options = Column(JSONB)
    warranty_basic_miles = Column(Integer)
    warranty_basic_years = Column(Integer)
    warranty_powertrain_miles = Column(Integer)
    warranty_powertrain_years = Column(Integer)
    image_urls = Column(ARRAY(String))
    video_urls = Column(ARRAY(String))
    description = Column(Text)
    vin_pattern = Column(String(50))
    country_origin = Column(String(50))
    is_electric = Column(Boolean, default=False, index=True)
    is_autonomous = Column(Boolean, default=False)
    has_awd = Column(Boolean, default=False)
    has_turbo = Column(Boolean, default=False)
    has_hybrid = Column(Boolean, default=False)
    rating = Column(Float, default=0.0)
    review_count = Column(Integer, default=0)
    popularity_score = Column(Integer, default=0, index=True)
    search_vector = Column(TSVECTOR)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(),
                        onupdate=func.now())

    motorcycles = relationship("Motorcycle", back_populates="vehicle")
    telemetry_records = relationship("Telemetry", back_populates="vehicle")

    __table_args__ = (
        Index("idx_vehicles_make_model_year", "make", "model", "year"),
        Index("idx_vehicles_popularity_score", "popularity_score", "rating"),
        Index("idx_vehicles_body_type_year", "body_type", "year"),
        Index("idx_vehicles_search_vector", "search_vector",
              postgresql_using="gin"),
        Index("idx_vehicles_price_range", "msrp", "year"),
        UniqueConstraint("make", "model", "year", "trim",
                         name="uq_vehicle_identity"),
    )

    @hybrid_property
    def full_name(self):
        return f"{self.year} {self.make} {self.model}"

    @hybrid_property
    def is_high_performance(self):
        return self.horsepower and self.horsepower > 400

    def to_search_document(self) -> dict:
        return {
            "id": str(self.id),
            "make": self.make,
            "model": self.model,
            "year": self.year,
            "price": float(self.msrp or 0),
            "category": "vehicle",
            "subcategory": self.body_type or "unknown",
            "description": self.description or "",
            "features": self.features or [],
            "specs": {
                "horsepower": self.horsepower,
                "engine": self.engine_type,
                "transmission": self.transmission,
                "drivetrain": self.drivetrain,
            },
            "tags": [self.body_type, self.fuel_type, self.drivetrain],
            "rating": self.rating or 0.0,
            "review_count": self.review_count or 0,
            "availability": "active" if self.is_active else "inactive",
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class VehicleImage(Base):
    __tablename__ = "vehicle_images"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    vehicle_id = Column(UUID(as_uuid=True),
                        ForeignKey("vehicles.id", ondelete="CASCADE"))
    url = Column(String(500), nullable=False)
    alt_text = Column(String(200))
    is_primary = Column(Boolean, default=False)
    sort_order = Column(Integer, default=0)
    width = Column(Integer)
    height = Column(Integer)
    file_size_bytes = Column(Integer)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        Index("idx_vehicle_images_vehicle", "vehicle_id"),
    )


class VehicleReview(Base):
    __tablename__ = "vehicle_reviews"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    vehicle_id = Column(UUID(as_uuid=True),
                        ForeignKey("vehicles.id", ondelete="CASCADE"))
    user_id = Column(UUID(as_uuid=True),
                     ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    title = Column(String(200))
    content = Column(Text)
    rating = Column(SmallInteger, nullable=False)
    pros = Column(ARRAY(String))
    cons = Column(ARRAY(String))
    ownership_months = Column(Integer)
    miles_driven = Column(Integer)
    is_verified = Column(Boolean, default=False)
    helpful_count = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        Index("idx_vehicle_reviews_vehicle", "vehicle_id"),
        Index("idx_vehicle_reviews_rating", "vehicle_id", "rating"),
    )
