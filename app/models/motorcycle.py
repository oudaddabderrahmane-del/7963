from sqlalchemy import (Column, Integer, BigInteger, String, Float,
                         Boolean, DateTime, Text, JSON, Index,
                         UniqueConstraint, ForeignKey, Enum,
                         select, func, Numeric, SmallInteger)
from sqlalchemy.dialects.postgresql import UUID, ARRAY, JSONB, TSVECTOR
from sqlalchemy.orm import relationship
from sqlalchemy.ext.hybrid import hybrid_property
import uuid

from app.core.database import Base


class Motorcycle(Base):
    __tablename__ = "motorcycles"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    vehicle_id = Column(UUID(as_uuid=True),
                        ForeignKey("vehicles.id", ondelete="SET NULL"),
                        nullable=True)
    make = Column(String(100), nullable=False, index=True)
    model = Column(String(200), nullable=False, index=True)
    year = Column(SmallInteger, nullable=False, index=True)
    category = Column(String(50), index=True)
    subcategory = Column(String(50))
    engine_type = Column(String(50))
    engine_displacement_cc = Column(Integer)
    cooling_system = Column(String(30))
    bore_stroke = Column(String(30))
    compression_ratio = Column(Float)
    fuel_system = Column(String(50))
    starter = Column(String(30))
    ignition = Column(String(30))
    horsepower = Column(Integer, index=True)
    torque_nm = Column(Float)
    top_speed_mph = Column(Integer)
    transmission = Column(String(30))
    final_drive = Column(String(30))
    clutch = Column(String(30))
    frame_type = Column(String(100))
    front_suspension = Column(String(200))
    rear_suspension = Column(String(200))
    front_brakes = Column(String(100))
    rear_brakes = Column(String(100))
    abs = Column(Boolean, default=False)
    traction_control = Column(Boolean, default=False)
    wheelbase_mm = Column(Integer)
    seat_height_mm = Column(Integer)
    ground_clearance_mm = Column(Integer)
    dry_weight_kg = Column(Float)
    wet_weight_kg = Column(Float)
    fuel_capacity_l = Column(Float)
    range_miles = Column(Integer)
    mpg = Column(Float)
    front_tire = Column(String(50))
    rear_tire = Column(String(50))
    front_wheel_diameter_in = Column(Float)
    rear_wheel_diameter_in = Column(Float)
    colors = Column(ARRAY(String))
    msrp = Column(Numeric(10, 2), index=True)
    features = Column(JSONB)
    specifications = Column(JSONB)
    image_urls = Column(ARRAY(String))
    description = Column(Text)
    is_electric = Column(Boolean, default=False, index=True)
    is_import = Column(Boolean, default=False)
    country_origin = Column(String(50))
    rating = Column(Float, default=0.0)
    review_count = Column(Integer, default=0)
    popularity_score = Column(Integer, default=0, index=True)
    search_vector = Column(TSVECTOR)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(),
                        onupdate=func.now())

    vehicle = relationship("Vehicle", back_populates="motorcycles")

    __table_args__ = (
        Index("idx_motorcycles_make_model_year", "make", "model", "year"),
        Index("idx_motorcycles_category", "category", "subcategory"),
        Index("idx_motorcycles_popularity", "popularity_score", "rating"),
        Index("idx_motorcycles_search_vector", "search_vector",
              postgresql_using="gin"),
        UniqueConstraint("make", "model", "year",
                         name="uq_motorcycle_identity"),
    )

    @hybrid_property
    def full_name(self):
        return f"{self.year} {self.make} {self.model}"

    def to_search_document(self) -> dict:
        return {
            "id": str(self.id),
            "make": self.make,
            "model": self.model,
            "year": self.year,
            "price": float(self.msrp or 0),
            "category": "motorcycle",
            "subcategory": self.category or "unknown",
            "description": self.description or "",
            "features": self.features or [],
            "specs": {
                "horsepower": self.horsepower,
                "engine": self.engine_type,
                "displacement": self.engine_displacement_cc,
                "weight": self.wet_weight_kg,
            },
            "tags": [self.category, "motorcycle"],
            "rating": self.rating or 0.0,
            "review_count": self.review_count or 0,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
