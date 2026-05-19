from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, desc, func

from app.core.database import db
from app.models.user import User
from app.models.company import CompanyProfile
from app.models.rider import RiderProfile
from app.models.recruitment import RecruitmentJob, JobApplication
from app.middleware.auth import require_auth, require_role

router = APIRouter(prefix="/api/v1/recruitment", tags=["recruitment"])


@router.post("/jobs")
async def create_job(data: dict, user: User = Depends(require_role("company"))):
    company = await db.fetch_one(select(CompanyProfile).where(CompanyProfile.user_id == user.id))
    if not company:
        raise HTTPException(status_code=400, detail="Create a company profile first")

    job = RecruitmentJob(
        company_id=company.id,
        title=data.get("title", ""),
        description=data.get("description", ""),
        category=data.get("category", ""),
        job_type=data.get("job_type", "full_time"),
        location=data.get("location"),
        is_remote=data.get("is_remote", False),
        salary_min=data.get("salary_min"),
        salary_max=data.get("salary_max"),
        experience_level=data.get("experience_level"),
        requirements=data.get("requirements", []),
        skills=data.get("skills", []),
    )
    async with db.get_session() as session:
        session.add(job)
        await session.commit()
        await session.refresh(job)

    return {"success": True, "data": {"id": str(job.id), "title": job.title}}


@router.get("/jobs")
async def list_jobs(
    category: Optional[str] = Query(None),
    job_type: Optional[str] = Query(None),
    is_remote: Optional[bool] = Query(None),
    company_id: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    query = select(RecruitmentJob).where(RecruitmentJob.is_active == True)
    if category:
        query = query.where(RecruitmentJob.category == category)
    if job_type:
        query = query.where(RecruitmentJob.job_type == job_type)
    if is_remote is not None:
        query = query.where(RecruitmentJob.is_remote == is_remote)
    if company_id:
        query = query.where(RecruitmentJob.company_id == company_id)

    query = query.order_by(desc(RecruitmentJob.created_at))
    total_q = select(func.count()).select_from(query.subquery())
    total = await db.scalar(total_q)
    query = query.offset((page - 1) * page_size).limit(page_size)
    rows = await db.fetch_all(query)

    return {
        "success": True,
        "data": [
            {
                "id": str(r.id),
                "company_id": str(r.company_id),
                "title": r.title,
                "category": r.category,
                "job_type": r.job_type,
                "location": r.location,
                "is_remote": r.is_remote,
                "salary_min": r.salary_min,
                "salary_max": r.salary_max,
                "experience_level": r.experience_level,
                "application_count": r.application_count,
                "created_at": r.created_at.isoformat() if r.created_at else None,
            }
            for r in rows
        ],
        "total": total or 0,
        "page": page,
        "page_size": page_size,
    }


@router.post("/jobs/{job_id}/apply")
async def apply_to_job(job_id: str, data: dict, user: User = Depends(require_role("rider"))):
    rider = await db.fetch_one(select(RiderProfile).where(RiderProfile.user_id == user.id))
    if not rider:
        raise HTTPException(status_code=400, detail="Create a rider profile first")

    existing = await db.fetch_one(
        select(JobApplication).where(JobApplication.job_id == job_id, JobApplication.rider_id == rider.id)
    )
    if existing:
        raise HTTPException(status_code=400, detail="Already applied to this job")

    application = JobApplication(
        job_id=job_id,
        rider_id=rider.id,
        cover_letter=data.get("cover_letter"),
        proposed_salary=data.get("proposed_salary"),
    )
    async with db.get_session() as session:
        session.add(application)
        job = await session.get(RecruitmentJob, job_id)
        if job:
            job.application_count = (job.application_count or 0) + 1
        await session.commit()

    return {"success": True, "message": "Application submitted"}


@router.get("/applications")
async def list_applications(
    status_filter: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    user: User = Depends(require_auth),
):
    company = await db.fetch_one(select(CompanyProfile).where(CompanyProfile.user_id == user.id))
    if company:
        query = (
            select(JobApplication)
            .join(RecruitmentJob)
            .where(RecruitmentJob.company_id == company.id)
        )
    else:
        rider = await db.fetch_one(select(RiderProfile).where(RiderProfile.user_id == user.id))
        if not rider:
            raise HTTPException(status_code=400, detail="No profile found")
        query = select(JobApplication).where(JobApplication.rider_id == rider.id)

    if status_filter:
        query = query.where(JobApplication.status == status_filter)
    query = query.order_by(desc(JobApplication.created_at)).offset((page - 1) * page_size).limit(page_size)
    rows = await db.fetch_all(query)

    return {
        "success": True,
        "data": [
            {
                "id": str(r.id),
                "job_id": str(r.job_id),
                "rider_id": str(r.rider_id),
                "status": r.status,
                "stage": r.stage,
                "created_at": r.created_at.isoformat() if r.created_at else None,
            }
            for r in rows
        ],
    }


@router.post("/applications/{app_id}/advance")
async def advance_application(app_id: str, data: dict, user: User = Depends(require_role("company"))):
    async with db.get_session() as session:
        app = await session.get(JobApplication, app_id)
        if not app:
            raise HTTPException(status_code=404, detail="Application not found")
        new_status = data.get("status", "")
        if new_status in ("reviewing", "shortlisted", "interviewed", "offered", "accepted", "rejected"):
            app.status = new_status
            app.stage = (app.stage or 0) + 1
            await session.commit()
            return {"success": True, "data": {"status": app.status, "stage": app.stage}}
    raise HTTPException(status_code=400, detail="Invalid status")
