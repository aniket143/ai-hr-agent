from datetime import datetime

from pydantic import BaseModel

from app.models.recruitment import ApplicationStatus, JobStatus


class JobPostingCreate(BaseModel):
    title: str
    department: str
    description: str
    requirements: str
    salary_min: float | None = None
    salary_max: float | None = None
    location: str
    employment_type: str = "full_time"


class JobPostingUpdate(BaseModel):
    title: str | None = None
    department: str | None = None
    description: str | None = None
    requirements: str | None = None
    salary_min: float | None = None
    salary_max: float | None = None
    location: str | None = None
    employment_type: str | None = None
    status: JobStatus | None = None


class JobPostingResponse(BaseModel):
    id: int
    title: str
    department: str
    description: str
    requirements: str
    salary_min: float | None = None
    salary_max: float | None = None
    location: str
    employment_type: str
    status: JobStatus
    created_at: datetime | None = None
    updated_at: datetime | None = None

    model_config = {"from_attributes": True}


class ApplicantCreate(BaseModel):
    job_id: int
    first_name: str
    last_name: str
    email: str
    phone: str | None = None
    resume_text: str | None = None
    cover_letter: str | None = None


class ApplicantUpdate(BaseModel):
    status: ApplicationStatus | None = None
    ai_score: float | None = None
    ai_summary: str | None = None


class ApplicantResponse(BaseModel):
    id: int
    job_id: int
    first_name: str
    last_name: str
    email: str
    phone: str | None = None
    resume_text: str | None = None
    cover_letter: str | None = None
    status: ApplicationStatus
    ai_score: float | None = None
    ai_summary: str | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None

    model_config = {"from_attributes": True}
