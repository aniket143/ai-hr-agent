from datetime import datetime

from pydantic import BaseModel

from app.models.review import ReviewPeriod, ReviewStatus


class ReviewCreate(BaseModel):
    employee_id: int
    reviewer_id: int
    period: ReviewPeriod
    year: int
    overall_rating: float
    strengths: str | None = None
    improvements: str | None = None
    goals: str | None = None
    comments: str | None = None


class ReviewUpdate(BaseModel):
    overall_rating: float | None = None
    strengths: str | None = None
    improvements: str | None = None
    goals: str | None = None
    comments: str | None = None
    status: ReviewStatus | None = None
    ai_summary: str | None = None


class ReviewResponse(BaseModel):
    id: int
    employee_id: int
    reviewer_id: int
    period: ReviewPeriod
    year: int
    overall_rating: float
    strengths: str | None = None
    improvements: str | None = None
    goals: str | None = None
    comments: str | None = None
    status: ReviewStatus
    ai_summary: str | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None

    model_config = {"from_attributes": True}


class GoalCreate(BaseModel):
    employee_id: int
    title: str
    description: str | None = None
    target_date: str | None = None


class GoalUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    target_date: str | None = None
    progress: int | None = None
    status: str | None = None


class GoalResponse(BaseModel):
    id: int
    employee_id: int
    title: str
    description: str | None = None
    target_date: str | None = None
    progress: int
    status: str
    created_at: datetime | None = None
    updated_at: datetime | None = None

    model_config = {"from_attributes": True}
