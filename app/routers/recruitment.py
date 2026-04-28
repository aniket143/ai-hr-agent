from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.recruitment import Applicant, JobPosting
from app.schemas.recruitment import (
    ApplicantCreate,
    ApplicantResponse,
    ApplicantUpdate,
    JobPostingCreate,
    JobPostingResponse,
    JobPostingUpdate,
)
from app.services.ai_agent import ai_agent

router = APIRouter(prefix="/api/recruitment", tags=["recruitment"])


@router.get("/jobs", response_model=list[JobPostingResponse])
async def list_job_postings(
    status: str | None = None,
    department: str | None = None,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
):
    query = select(JobPosting)
    if status:
        query = query.where(JobPosting.status == status)
    if department:
        query = query.where(JobPosting.department == department)
    query = query.offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/jobs/{job_id}", response_model=JobPostingResponse)
async def get_job_posting(job_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(JobPosting).where(JobPosting.id == job_id))
    job = result.scalar_one_or_none()
    if not job:
        raise HTTPException(status_code=404, detail="Job posting not found")
    return job


@router.post("/jobs", response_model=JobPostingResponse, status_code=201)
async def create_job_posting(data: JobPostingCreate, db: AsyncSession = Depends(get_db)):
    job = JobPosting(**data.model_dump())
    db.add(job)
    await db.commit()
    await db.refresh(job)
    return job


@router.put("/jobs/{job_id}", response_model=JobPostingResponse)
async def update_job_posting(job_id: int, data: JobPostingUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(JobPosting).where(JobPosting.id == job_id))
    job = result.scalar_one_or_none()
    if not job:
        raise HTTPException(status_code=404, detail="Job posting not found")

    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(job, field, value)

    await db.commit()
    await db.refresh(job)
    return job


@router.get("/applicants", response_model=list[ApplicantResponse])
async def list_applicants(
    job_id: int | None = None,
    status: str | None = None,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
):
    query = select(Applicant)
    if job_id:
        query = query.where(Applicant.job_id == job_id)
    if status:
        query = query.where(Applicant.status == status)
    query = query.offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


@router.post("/applicants", response_model=ApplicantResponse, status_code=201)
async def create_applicant(data: ApplicantCreate, db: AsyncSession = Depends(get_db)):
    applicant = Applicant(**data.model_dump())
    db.add(applicant)
    await db.commit()
    await db.refresh(applicant)
    return applicant


@router.put("/applicants/{applicant_id}", response_model=ApplicantResponse)
async def update_applicant(applicant_id: int, data: ApplicantUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Applicant).where(Applicant.id == applicant_id))
    applicant = result.scalar_one_or_none()
    if not applicant:
        raise HTTPException(status_code=404, detail="Applicant not found")

    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(applicant, field, value)

    await db.commit()
    await db.refresh(applicant)
    return applicant


@router.post("/applicants/{applicant_id}/screen")
async def screen_applicant(applicant_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Applicant).where(Applicant.id == applicant_id))
    applicant = result.scalar_one_or_none()
    if not applicant:
        raise HTTPException(status_code=404, detail="Applicant not found")

    if not applicant.resume_text:
        raise HTTPException(status_code=400, detail="No resume text available for screening")

    job_result = await db.execute(select(JobPosting).where(JobPosting.id == applicant.job_id))
    job = job_result.scalar_one_or_none()
    if not job:
        raise HTTPException(status_code=404, detail="Associated job posting not found")

    screening = await ai_agent.screen_resume(applicant.resume_text, job.description, job.requirements)

    applicant.ai_score = screening.get("score", 0)
    applicant.ai_summary = screening.get("summary", "")
    applicant.status = "screening"
    await db.commit()
    await db.refresh(applicant)

    return {"applicant_id": applicant_id, "screening_result": screening}
