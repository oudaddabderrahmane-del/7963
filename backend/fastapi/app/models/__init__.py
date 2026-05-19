"""
SQLAlchemy models for database tables.
"""

from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, Float, ForeignKey, Table, TIMESTAMP, JSON, Enum as SQLEnum
from sqlalchemy.orm import relationship
from datetime import datetime
from enum import Enum
from app.core.database import Base


# Association tables
followers_association = Table(
    'followers',
    Base.metadata,
    Column('follower_id', Integer, ForeignKey('users.id')),
    Column('following_id', Integer, ForeignKey('users.id'))
)


class UserRole(str, Enum):
    """User role enumeration."""
    ADMIN = "admin"
    MODERATOR = "moderator"
    USER = "user"


class User(Base):
    """User model."""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(255), unique=True, index=True, nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    full_name = Column(String(255), nullable=True)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True, index=True)
    is_verified = Column(Boolean, default=False)
    is_admin = Column(Boolean, default=False)
    role = Column(SQLEnum(UserRole), default=UserRole.USER)
    bio = Column(Text, nullable=True)
    avatar_url = Column(String(512), nullable=True)
    cover_url = Column(String(512), nullable=True)
    location = Column(String(255), nullable=True)
    website = Column(String(512), nullable=True)
    birth_date = Column(DateTime, nullable=True)
    created_at = Column(TIMESTAMP, default=datetime.utcnow, index=True)
    updated_at = Column(TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    posts = relationship("Post", back_populates="author", foreign_keys="Post.author_id")
    comments = relationship("Comment", back_populates="author")
    likes = relationship("Like", back_populates="user")
    followers = relationship(
        "User",
        secondary=followers_association,
        primaryjoin=id == followers_association.c.follower_id,
        secondaryjoin=id == followers_association.c.following_id,
        backref="following"
    )
    
    def __repr__(self):
        return f"<User {self.username}>"


class Post(Base):
    """Post model."""
    __tablename__ = "posts"
    
    id = Column(Integer, primary_key=True, index=True)
    author_id = Column(Integer, ForeignKey('users.id'), nullable=False, index=True)
    title = Column(String(512), nullable=False)
    content = Column(Text, nullable=False)
    image_url = Column(String(512), nullable=True)
    video_url = Column(String(512), nullable=True)
    is_published = Column(Boolean, default=False)
    created_at = Column(TIMESTAMP, default=datetime.utcnow, index=True)
    updated_at = Column(TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    author = relationship("User", back_populates="posts", foreign_keys=[author_id])
    comments = relationship("Comment", back_populates="post", cascade="all, delete-orphan")
    likes = relationship("Like", back_populates="post", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Post {self.id}: {self.title}>"


class Comment(Base):
    """Comment model."""
    __tablename__ = "comments"
    
    id = Column(Integer, primary_key=True, index=True)
    post_id = Column(Integer, ForeignKey('posts.id'), nullable=False, index=True)
    author_id = Column(Integer, ForeignKey('users.id'), nullable=False, index=True)
    content = Column(Text, nullable=False)
    created_at = Column(TIMESTAMP, default=datetime.utcnow, index=True)
    updated_at = Column(TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    post = relationship("Post", back_populates="comments")
    author = relationship("User", back_populates="comments")
    
    def __repr__(self):
        return f"<Comment {self.id}>"


class Like(Base):
    """Like model."""
    __tablename__ = "likes"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False, index=True)
    post_id = Column(Integer, ForeignKey('posts.id'), nullable=False, index=True)
    created_at = Column(TIMESTAMP, default=datetime.utcnow, index=True)
    
    # Relationships
    user = relationship("User", back_populates="likes")
    post = relationship("Post", back_populates="likes")
    
    def __repr__(self):
        return f"<Like {self.id}>"


class Vehicle(Base):
    """Vehicle model."""
    __tablename__ = "vehicles"
    
    id = Column(Integer, primary_key=True, index=True)
    brand_id = Column(Integer, ForeignKey('brands.id'), nullable=False)
    name = Column(String(255), nullable=False, index=True)
    model = Column(String(255), nullable=False)
    year = Column(Integer, nullable=False)
    type = Column(String(100), nullable=False)  # car, motorcycle, truck, etc.
    engine_type = Column(String(100), nullable=True)  # ICE, EV, HYBRID
    power = Column(Float, nullable=True)  # in kW
    torque = Column(Float, nullable=True)  # in Nm
    weight = Column(Float, nullable=True)  # in kg
    acceleration_0_100 = Column(Float, nullable=True)  # 0-100 km/h in seconds
    top_speed = Column(Float, nullable=True)  # in km/h
    description = Column(Text, nullable=True)
    image_url = Column(String(512), nullable=True)
    specifications = Column(JSON, nullable=True)
    created_at = Column(TIMESTAMP, default=datetime.utcnow, index=True)
    updated_at = Column(TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    brand = relationship("Brand", back_populates="vehicles")
    
    def __repr__(self):
        return f"<Vehicle {self.name}>"


class Brand(Base):
    """Brand model."""
    __tablename__ = "brands"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), unique=True, nullable=False, index=True)
    country = Column(String(100), nullable=True)
    logo_url = Column(String(512), nullable=True)
    website = Column(String(512), nullable=True)
    founded_year = Column(Integer, nullable=True)
    description = Column(Text, nullable=True)
    created_at = Column(TIMESTAMP, default=datetime.utcnow, index=True)
    
    # Relationships
    vehicles = relationship("Vehicle", back_populates="brand", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Brand {self.name}>"


class Track(Base):
    """Racing track model."""
    __tablename__ = "tracks"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), unique=True, nullable=False, index=True)
    country = Column(String(100), nullable=False)
    city = Column(String(100), nullable=False)
    length = Column(Float, nullable=True)  # in km
    turns = Column(Integer, nullable=True)
    elevation_change = Column(Float, nullable=True)  # in meters
    layout = Column(String(255), nullable=True)
    type = Column(String(100), nullable=True)  # street, circuit, rally, etc.
    description = Column(Text, nullable=True)
    image_url = Column(String(512), nullable=True)
    created_at = Column(TIMESTAMP, default=datetime.utcnow, index=True)
    
    def __repr__(self):
        return f"<Track {self.name}>"


class Championship(Base):
    """Motorsport championship model."""
    __tablename__ = "championships"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    year = Column(Integer, nullable=False)
    sport = Column(String(100), nullable=False)  # F1, MotoGP, etc.
    description = Column(Text, nullable=True)
    image_url = Column(String(512), nullable=True)
    created_at = Column(TIMESTAMP, default=datetime.utcnow, index=True)
    
    def __repr__(self):
        return f"<Championship {self.name} {self.year}>"


class Product(Base):
    """Product model."""
    __tablename__ = "products"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=True)
    category = Column(String(100), nullable=False)
    price = Column(Float, nullable=False)
    currency = Column(String(10), default="USD")
    stock = Column(Integer, default=0)
    image_url = Column(String(512), nullable=True)
    specifications = Column(JSON, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(TIMESTAMP, default=datetime.utcnow, index=True)
    updated_at = Column(TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<Product {self.name}>"


class Video(Base):
    """Video model."""
    __tablename__ = "videos"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False, index=True)
    title = Column(String(512), nullable=False)
    description = Column(Text, nullable=True)
    video_url = Column(String(1024), nullable=True)
    thumbnail_url = Column(String(512), nullable=True)
    duration = Column(Integer, nullable=True)
    video_type = Column(String(50), default="upload")
    category = Column(String(100), nullable=True)
    views = Column(Integer, default=0)
    is_published = Column(Boolean, default=True)
    created_at = Column(TIMESTAMP, default=datetime.utcnow, index=True)
    updated_at = Column(TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<Video {self.id}: {self.title}>"


class VideoLike(Base):
    """Video like model."""
    __tablename__ = "video_likes"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False, index=True)
    video_id = Column(Integer, ForeignKey('videos.id'), nullable=False, index=True)
    created_at = Column(TIMESTAMP, default=datetime.utcnow, index=True)

    def __repr__(self):
        return f"<VideoLike {self.id}>"


class Livestream(Base):
    """Livestream model."""
    __tablename__ = "livestreams"
    
    id = Column(Integer, primary_key=True, index=True)
    author_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    category = Column(String(100), nullable=False)
    thumbnail_url = Column(String(512), nullable=True)
    stream_url = Column(String(512), nullable=True)
    is_live = Column(Boolean, default=False)
    viewers = Column(Integer, default=0)
    started_at = Column(TIMESTAMP, nullable=True)
    ended_at = Column(TIMESTAMP, nullable=True)
    created_at = Column(TIMESTAMP, default=datetime.utcnow, index=True)
    
    def __repr__(self):
        return f"<Livestream {self.title}>"


class Telemetry(Base):
    """Telemetry data model for sim racing."""
    __tablename__ = "telemetry"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    track_id = Column(Integer, ForeignKey('tracks.id'), nullable=True)
    vehicle_id = Column(Integer, ForeignKey('vehicles.id'), nullable=True)
    lap_time = Column(Float, nullable=True)
    top_speed = Column(Float, nullable=True)
    avg_speed = Column(Float, nullable=True)
    gear_changes = Column(Integer, nullable=True)
    braking_distance = Column(Float, nullable=True)
    cornering_speed = Column(Float, nullable=True)
    data = Column(JSON, nullable=True)
    created_at = Column(TIMESTAMP, default=datetime.utcnow, index=True)
    
    def __repr__(self):
        return f"<Telemetry {self.id}>"


class EngineeringProject(Base):
    """Engineering project model."""
    __tablename__ = "engineering_projects"
    
    id = Column(Integer, primary_key=True, index=True)
    author_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    category = Column(String(100), nullable=False)
    status = Column(String(50), default="active")  # active, completed, archived
    image_url = Column(String(512), nullable=True)
    documentation_url = Column(String(512), nullable=True)
    specifications = Column(JSON, nullable=True)
    created_at = Column(TIMESTAMP, default=datetime.utcnow, index=True)
    updated_at = Column(TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<EngineeringProject {self.title}>"
