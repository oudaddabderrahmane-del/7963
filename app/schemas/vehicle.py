from datetime import datetime
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, Field


class VehicleResponse(BaseModel):
    id: UUID
    owner_id: Optional[UUID] = None
    make: str
    model: str
    year: int
    category: str
    sub_category: Optional[str] = None
    engine_type: Optional[str] = None
    displacement_cc: Optional[float] = None
    horsepower: Optional[int] = None
    torque_nm: Optional[int] = None
    weight_kg: Optional[float] = None
    top_speed_kmh: Optional[int] = None
    acceleration_0_100: Optional[float] = None
    drivetrain: Optional[str] = None
    transmission: Optional[str] = None
    image_url: Optional[str] = None
    is_public: bool = True
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class GarageAddVehicle(BaseModel):
    vehicle_id: UUID
