from sqlalchemy import (Column, Integer, BigInteger, String, Float,
                         Boolean, DateTime, Text, JSON, Index,
                         UniqueConstraint, ForeignKey, Enum,
                         select, func, Numeric, SmallInteger)
from sqlalchemy.dialects.postgresql import UUID, ARRAY, JSONB, TSVECTOR
from sqlalchemy.orm import relationship
import uuid

from app.core.database import Base


class Project(Base):
    __tablename__ = "projects"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(300), nullable=False, index=True)
    slug = Column(String(300), unique=True, index=True)
    description = Column(Text)
    long_description = Column(Text)
    status = Column(String(30), default="draft", index=True)
    category = Column(String(100), index=True)
    subcategory = Column(String(100))
    tags = Column(ARRAY(String))
    owner_id = Column(UUID(as_uuid=True),
                      ForeignKey("users.id", ondelete="CASCADE"))
    owner_name = Column(String(200))
    team_members = Column(ARRAY(String))
    github_url = Column(String(500))
    documentation_url = Column(String(500))
    demo_url = Column(String(500))
    license_type = Column(String(50))
    version = Column(String(20))
    stars_count = Column(Integer, default=0)
    fork_count = Column(Integer, default=0)
    contributor_count = Column(Integer, default=0)
    commit_count = Column(Integer, default=0)
    open_issue_count = Column(Integer, default=0)
    closed_issue_count = Column(Integer, default=0)
    start_date = Column(DateTime(timezone=True))
    target_end_date = Column(DateTime(timezone=True))
    actual_end_date = Column(DateTime(timezone=True))
    budget = Column(Numeric(15, 2))
    budget_currency = Column(String(3), default="USD")
    technologies = Column(ARRAY(String))
    hardware_used = Column(ARRAY(String))
    vehicle_id = Column(UUID(as_uuid=True),
                        ForeignKey("vehicles.id", ondelete="SET NULL"),
                        nullable=True)
    image_urls = Column(ARRAY(String))
    cover_image_url = Column(String(500))
    is_open_source = Column(Boolean, default=False)
    is_featured = Column(Boolean, default=False)
    is_public = Column(Boolean, default=True)
    difficulty = Column(String(30))
    estimated_hours = Column(Integer)
    search_vector = Column(TSVECTOR)
    rating = Column(Float, default=0.0)
    review_count = Column(Integer, default=0)
    popularity_score = Column(Integer, default=0, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(),
                        onupdate=func.now())

    __table_args__ = (
        Index("idx_projects_status_category", "status", "category"),
        Index("idx_projects_owner", "owner_id", "status"),
        Index("idx_projects_popularity", "popularity_score", "stars_count"),
        Index("idx_projects_search_vector", "search_vector",
              postgresql_using="gin"),
        Index("idx_projects_tech", "technologies", postgresql_using="gin"),
    )

    def to_search_document(self) -> dict:
        return {
            "id": str(self.id),
            "title": self.title,
            "description": self.description or "",
            "tags": self.tags or [],
            "category": self.category or "",
            "subcategory": self.subcategory or "",
            "status": self.status,
            "stars_count": self.stars_count or 0,
            "fork_count": self.fork_count or 0,
            "technologies": self.technologies or [],
            "difficulty": self.difficulty or "",
            "rating": self.rating or 0.0,
            "is_open_source": self.is_open_source,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class ProjectTask(Base):
    __tablename__ = "project_tasks"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True),
                        ForeignKey("projects.id", ondelete="CASCADE"))
    title = Column(String(300), nullable=False)
    description = Column(Text)
    status = Column(String(30), default="todo")
    priority = Column(String(20), default="medium")
    assignee_id = Column(UUID(as_uuid=True),
                         ForeignKey("users.id", ondelete="SET NULL"))
    assignee_name = Column(String(100))
    estimated_hours = Column(Float)
    actual_hours = Column(Float)
    due_date = Column(DateTime(timezone=True))
    completed_at = Column(DateTime(timezone=True))
    sort_order = Column(Integer, default=0)
    parent_task_id = Column(UUID(as_uuid=True),
                            ForeignKey("project_tasks.id"),
                            nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(),
                        onupdate=func.now())

    subtasks = relationship("ProjectTask", backref="parent_task",
                            remote_side=[id], lazy="selectin")

    __table_args__ = (
        Index("idx_project_tasks_project", "project_id", "status"),
        Index("idx_project_tasks_assignee", "assignee_id", "status"),
    )
