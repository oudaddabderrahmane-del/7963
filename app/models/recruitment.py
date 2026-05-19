from sqlalchemy import (Column, Integer, String, Float, Boolean, DateTime,
                         Text, Index, ForeignKey, func, Enum as SAEnum)
from sqlalchemy.dialects.postgresql import UUID, ARRAY, JSONB
from sqlalchemy.orm import relationship
import uuid
import enum

from app.core.database import Base


class JobType(str, enum.Enum):
    full_time = "full_time"
    part_time = "part_time"
    contract = "contract"
    freelance = "freelance"
    internship = "internship"


class ApplicationStatus(str, enum.Enum):
    pending = "pending"
    reviewing = "reviewing"
    shortlisted = "shortlisted"
    interviewed = "interviewed"
    offered = "offered"
    accepted = "accepted"
    rejected = "rejected"
    withdrawn = "withdrawn"


class RecruitmentJob(Base):
    __tablename__ = "recruitment_jobs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("company_profiles.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    category = Column(String(100), nullable=False, index=True)
    job_type = Column(String(20), default="full_time")
    location = Column(String(200))
    is_remote = Column(Boolean, default=False)
    salary_min = Column(Integer)
    salary_max = Column(Integer)
    currency = Column(String(3), default="USD")
    experience_level = Column(String(50))
    requirements = Column(JSONB, default=list)
    benefits = Column(JSONB, default=list)
    skills = Column(ARRAY(String), index=True)
    application_count = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    is_featured = Column(Boolean, default=False)
    expires_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    company = relationship("CompanyProfile", back_populates="jobs")
    applications = relationship("JobApplication", back_populates="job")

    __table_args__ = (
        Index("idx_recruitment_job_category", "category", "is_active"),
        Index("idx_recruitment_job_company", "company_id", "is_active"),
        Index("idx_recruitment_job_created", "created_at"),
    )


class JobApplication(Base):
    __tablename__ = "job_applications"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    job_id = Column(UUID(as_uuid=True), ForeignKey("recruitment_jobs.id", ondelete="CASCADE"), nullable=False)
    rider_id = Column(UUID(as_uuid=True), ForeignKey("rider_profiles.id", ondelete="CASCADE"), nullable=False)
    cover_letter = Column(Text)
    proposed_salary = Column(Integer)
    currency = Column(String(3), default="USD")
    status = Column(String(20), default="pending", index=True)
    notes = Column(Text)
    stage = Column(Integer, default=0)
    rejection_reason = Column(Text)
    viewed_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    job = relationship("RecruitmentJob", back_populates="applications")
    rider = relationship("RiderProfile")

    __table_args__ = (
        Index("idx_job_applications_job", "job_id", "status"),
        Index("idx_job_applications_rider", "rider_id", "status"),
        UniqueConstraint("job_id", "rider_id", name="uq_job_application"),
    )


class JobSkill(Base):
    __tablename__ = "job_skills"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(100), unique=True, nullable=False, index=True)
    category = Column(String(50))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
