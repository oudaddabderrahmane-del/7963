from pydantic import BaseModel


class VehicleBase(BaseModel):
    id: str
    name: str
    slug: str
    company: str
    company_id: str | None = None
    country: str
    year: int
    hp: float | None = None
    torque_nm: float | None = None
    top_speed_kmh: float | None = None
    zero_to_hundred: float | None = None
    weight_kg: float | None = None
    engine: str | None = None
    transmission: str | None = None
    drivetrain: str | None = None
    category: str
    body_type: str | None = None
    fuel_type: str | None = None
    image_url: str | None = None
    gallery: list[str] = []
    description: str | None = None
    rarity: str = "common"
    tags: list[str] = []
    search_text: str = ""
    is_electric: bool = False
    msrp_usd: float | None = None
    created_at: str = ""


class Vehicle(VehicleBase):
    type: str = "vehicle"
    vehicle_type: str = "car"
    variants: list[dict] = []
    metadata: dict = {}


class Track(BaseModel):
    id: str
    name: str
    slug: str
    country: str
    city: str | None = None
    type: str = "road"
    length_km: float
    turns: int | None = None
    elevation_change: int | None = None
    surface_type: str | None = None
    description: str | None = None
    image_url: str | None = None
    lap_record: float | None = None
    lap_record_vehicle: str | None = None
    lap_record_driver: str | None = None
    lap_record_year: int | None = None
    tags: list[str] = []
    search_text: str = ""
    major_events: list[str] = []
    created_at: str = ""


class Game(BaseModel):
    id: str
    name: str
    slug: str
    developer: str
    publisher: str | None = None
    release_year: int
    genre: str = "racing"
    platform: list[str] = []
    engine: str | None = None
    description: str | None = None
    cover_url: str | None = None
    rating: float | None = None
    vehicle_count: int | None = None
    track_count: int | None = None
    has_vr: bool = False
    has_multiplayer: bool = False
    has_crossplay: bool = False
    tags: list[str] = []
    search_text: str = ""
    created_at: str = ""


class Company(BaseModel):
    id: str
    name: str
    slug: str
    country: str
    founded_year: int | None = None
    website: str | None = None
    description: str | None = None
    logo_url: str | None = None
    cover_url: str | None = None
    vehicle_types: list[str] = []
    is_manufacturer: bool = True
    is_team: bool = False
    is_verified: bool = False
    tags: list[str] = []
    search_text: str = ""
    created_at: str = ""


class PickleDataset(BaseModel):
    name: str
    file_path: str
    record_count: int
    compressed_size_mb: float
    uncompressed_size_mb: float
    created_at: str
    checksum: str
    version: int = 1


class SearchResult(BaseModel):
    id: str
    type: str
    score: float
    data: dict = {}


class PopularItem(BaseModel):
    id: str
    type: str
    score: float
    view_count: int = 0
    like_count: int = 0
    share_count: int = 0
    period: str = "all_time"


class TrendingItem(BaseModel):
    id: str
    type: str
    score: float
    velocity: float = 0.0
    growth_rate: float = 0.0
    window_start: str = ""
    window_end: str = ""


class RecommendationItem(BaseModel):
    id: str
    type: str
    score: float
    reasons: list[str] = []
