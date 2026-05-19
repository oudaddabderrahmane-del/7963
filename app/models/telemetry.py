from sqlalchemy import (Column, Integer, BigInteger, String, Float,
                         Boolean, DateTime, Text, JSON, Index,
                         UniqueConstraint, ForeignKey, Enum,
                         select, func, Numeric, SmallInteger)
from sqlalchemy.dialects.postgresql import UUID, ARRAY, JSONB
from sqlalchemy.orm import relationship
import uuid

from app.core.database import Base


class Telemetry(Base):
    __tablename__ = "telemetry"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    vehicle_id = Column(UUID(as_uuid=True),
                        ForeignKey("vehicles.id", ondelete="CASCADE"),
                        index=True)
    session_id = Column(UUID(as_uuid=True), index=True)
    user_id = Column(UUID(as_uuid=True),
                     ForeignKey("users.id", ondelete="SET NULL"),
                     nullable=True)
    track_id = Column(UUID(as_uuid=True),
                      ForeignKey("tracks.id", ondelete="SET NULL"),
                      nullable=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now(),
                       index=True)
    session_type = Column(String(30))

    speed_mph = Column(Float)
    speed_kph = Column(Float)
    rpm = Column(Float)
    gear = Column(SmallInteger)
    throttle_position = Column(Float)
    brake_position = Column(Float)
    brake_pressure_psi = Column(Float)
    clutch_position = Column(Float)
    steering_angle_deg = Column(Float)

    gps_latitude = Column(Float)
    gps_longitude = Column(Float)
    gps_altitude_ft = Column(Float)
    gps_heading_deg = Column(Float)
    gps_speed_kph = Column(Float)
    gps_precision = Column(Float)
    gps_satellites = Column(SmallInteger)

    acceleration_x = Column(Float)
    acceleration_y = Column(Float)
    acceleration_z = Column(Float)
    gyro_x = Column(Float)
    gyro_y = Column(Float)
    gyro_z = Column(Float)
    yaw_deg = Column(Float)
    pitch_deg = Column(Float)
    roll_deg = Column(Float)

    engine_temp_c = Column(Float)
    engine_temp_f = Column(Float)
    oil_temp_c = Column(Float)
    oil_temp_f = Column(Float)
    oil_pressure_psi = Column(Float)
    coolant_temp_c = Column(Float)
    intake_air_temp_c = Column(Float)
    exhaust_gas_temp_c = Column(Float)
    fuel_pressure_psi = Column(Float)
    fuel_level_pct = Column(Float)
    fuel_flow_rate_gph = Column(Float)
    instant_mpg = Column(Float)
    average_mpg = Column(Float)

    battery_voltage = Column(Float)
    alternator_voltage = Column(Float)
    electrical_load_pct = Column(Float)

    tire_pressure_fl_psi = Column(Float)
    tire_pressure_fr_psi = Column(Float)
    tire_pressure_rl_psi = Column(Float)
    tire_pressure_rr_psi = Column(Float)
    tire_temp_fl_c = Column(Float)
    tire_temp_fr_c = Column(Float)
    tire_temp_rl_c = Column(Float)
    tire_temp_rr_c = Column(Float)

    suspension_travel_fl_mm = Column(Float)
    suspension_travel_fr_mm = Column(Float)
    suspension_travel_rl_mm = Column(Float)
    suspension_travel_rr_mm = Column(Float)
    ride_height_mm = Column(Float)

    lap_number = Column(Integer)
    lap_time_seconds = Column(Float)
    sector_1_time = Column(Float)
    sector_2_time = Column(Float)
    sector_3_time = Column(Float)
    sector_4_time = Column(Float, nullable=True)
    lap_distance_m = Column(Float)
    total_distance_m = Column(Float)
    position_on_track = Column(Float)

    abs_active = Column(Boolean, default=False)
    traction_control_active = Column(Boolean, default=False)
    esp_active = Column(Boolean, default=False)
    drs_active = Column(Boolean, default=False)
    kers_active = Column(Boolean, default=False)
    launch_control_active = Column(Boolean, default=False)
    pit_limiter_active = Column(Boolean, default=False)
    flag_status = Column(String(30))
    flag_color = Column(String(20))

    ecu_log = Column(JSONB)
    fault_codes = Column(ARRAY(String))
    raw_data = Column(JSONB)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    vehicle = relationship("Vehicle", back_populates="telemetry_records")

    __table_args__ = (
        Index("idx_telemetry_session_time", "session_id", "timestamp"),
        Index("idx_telemetry_vehicle_time", "vehicle_id", "timestamp"),
        Index("idx_telemetry_lap", "session_id", "lap_number"),
        Index("idx_telemetry_gps", "gps_latitude", "gps_longitude"),
        Index("idx_telemetry_speed_time", "speed_mph", "timestamp"),
        Index("idx_telemetry_user_session", "user_id", "session_id"),
        PrimaryKeyConstraint("id", name="pk_telemetry"),
    )


from sqlalchemy import PrimaryKeyConstraint


class TelemetrySession(Base):
    __tablename__ = "telemetry_sessions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    vehicle_id = Column(UUID(as_uuid=True),
                        ForeignKey("vehicles.id", ondelete="CASCADE"))
    user_id = Column(UUID(as_uuid=True),
                     ForeignKey("users.id", ondelete="SET NULL"))
    track_id = Column(UUID(as_uuid=True),
                      ForeignKey("tracks.id", ondelete="SET NULL"))
    session_type = Column(String(30))
    start_time = Column(DateTime(timezone=True), nullable=False)
    end_time = Column(DateTime(timezone=True))
    duration_seconds = Column(Integer)
    total_laps = Column(Integer)
    total_distance_km = Column(Float)
    max_speed_mph = Column(Float)
    avg_speed_mph = Column(Float)
    best_lap_time = Column(Float)
    best_sector_1 = Column(Float)
    best_sector_2 = Column(Float)
    best_sector_3 = Column(Float)
    device_id = Column(String(100))
    device_type = Column(String(50))
    notes = Column(Text)
    weather_conditions = Column(String(100))
    ambient_temp_c = Column(Float)
    track_temp_c = Column(Float)
    data_points = Column(BigInteger, default=0)
    file_url = Column(String(500))
    is_public = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        Index("idx_telemetry_sessions_vehicle", "vehicle_id", "start_time"),
        Index("idx_telemetry_sessions_user", "user_id", "start_time"),
        Index("idx_telemetry_sessions_track", "track_id", "start_time"),
    )
