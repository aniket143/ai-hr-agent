from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.review import Goal, PerformanceReview
from app.schemas.review import (
    GoalCreate,
    GoalResponse,
    GoalUpdate,
    ReviewCreate,
    ReviewResponse,
    ReviewUpdate,
)
from app.services.ai_agent import ai_agent

router = APIRouter(prefix="/api/reviews", tags=["reviews"])


@router.get("/", response_model=list[ReviewResponse])
async def list_reviews(
    employee_id: int | None = None,
    year: int | None = None,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
):
    query = select(PerformanceReview)
    if employee_id:
        query = query.where(PerformanceReview.employee_id == employee_id)
    if year:
        query = query.where(PerformanceReview.year == year)
    query = query.offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/{review_id}", response_model=ReviewResponse)
async def get_review(review_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(PerformanceReview).where(PerformanceReview.id == review_id))
    review = result.scalar_one_or_none()
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    return review


@router.post("/", response_model=ReviewResponse, status_code=201)
async def create_review(data: ReviewCreate, db: AsyncSession = Depends(get_db)):
    review = PerformanceReview(**data.model_dump())
    db.add(review)
    await db.commit()
    await db.refresh(review)
    return review


@router.put("/{review_id}", response_model=ReviewResponse)
async def update_review(review_id: int, data: ReviewUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(PerformanceReview).where(PerformanceReview.id == review_id))
    review = result.scalar_one_or_none()
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")

    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(review, field, value)

    await db.commit()
    await db.refresh(review)
    return review


@router.post("/{review_id}/ai-summary")
async def generate_ai_summary(review_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(PerformanceReview).where(PerformanceReview.id == review_id))
    review = result.scalar_one_or_none()
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")

    review_data = {
        "overall_rating": review.overall_rating,
        "strengths": review.strengths,
        "improvements": review.improvements,
        "goals": review.goals,
        "comments": review.comments,
    }
    summary = await ai_agent.generate_review_summary(review_data)
    review.ai_summary = summary
    await db.commit()
    await db.refresh(review)

    return {"review_id": review_id, "ai_summary": summary}


@router.get("/goals/list", response_model=list[GoalResponse])
async def list_goals(
    employee_id: int | None = None,
    status: str | None = None,
    db: AsyncSession = Depends(get_db),
):
    query = select(Goal)
    if employee_id:
        query = query.where(Goal.employee_id == employee_id)
    if status:
        query = query.where(Goal.status == status)
    result = await db.execute(query)
    return result.scalars().all()


@router.post("/goals", response_model=GoalResponse, status_code=201)
async def create_goal(data: GoalCreate, db: AsyncSession = Depends(get_db)):
    goal = Goal(**data.model_dump())
    db.add(goal)
    await db.commit()
    await db.refresh(goal)
    return goal


@router.put("/goals/{goal_id}", response_model=GoalResponse)
async def update_goal(goal_id: int, data: GoalUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Goal).where(Goal.id == goal_id))
    goal = result.scalar_one_or_none()
    if not goal:
        raise HTTPException(status_code=404, detail="Goal not found")

    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(goal, field, value)

    await db.commit()
    await db.refresh(goal)
    return goal
