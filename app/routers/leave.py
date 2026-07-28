from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.leave import LeaveBalance, LeaveRequest
from app.schemas.leave import LeaveBalanceResponse, LeaveRequestCreate, LeaveRequestResponse, LeaveRequestUpdate

router = APIRouter(prefix="/api/leave", tags=["leave"])


@router.get("/requests", response_model=list[LeaveRequestResponse])
async def list_leave_requests(
    employee_id: int | None = None,
    status: str | None = None,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
):
    query = select(LeaveRequest)
    if employee_id:
        query = query.where(LeaveRequest.employee_id == employee_id)
    if status:
        query = query.where(LeaveRequest.status == status)
    query = query.offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/requests/{request_id}", response_model=LeaveRequestResponse)
async def get_leave_request(request_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(LeaveRequest).where(LeaveRequest.id == request_id))
    leave_req = result.scalar_one_or_none()
    if not leave_req:
        raise HTTPException(status_code=404, detail="Leave request not found")
    return leave_req


@router.post("/requests", response_model=LeaveRequestResponse, status_code=201)
async def create_leave_request(data: LeaveRequestCreate, db: AsyncSession = Depends(get_db)):
    if data.end_date < data.start_date:
        raise HTTPException(status_code=400, detail="End date must be after start date")

    leave_req = LeaveRequest(**data.model_dump())
    db.add(leave_req)
    await db.commit()
    await db.refresh(leave_req)
    return leave_req


@router.put("/requests/{request_id}", response_model=LeaveRequestResponse)
async def update_leave_request(request_id: int, data: LeaveRequestUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(LeaveRequest).where(LeaveRequest.id == request_id))
    leave_req = result.scalar_one_or_none()
    if not leave_req:
        raise HTTPException(status_code=404, detail="Leave request not found")

    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(leave_req, field, value)

    await db.commit()
    await db.refresh(leave_req)
    return leave_req


@router.get("/balance/{employee_id}", response_model=list[LeaveBalanceResponse])
async def get_leave_balance(employee_id: int, year: int | None = None, db: AsyncSession = Depends(get_db)):
    query = select(LeaveBalance).where(LeaveBalance.employee_id == employee_id)
    if year:
        query = query.where(LeaveBalance.year == year)
    result = await db.execute(query)
    return result.scalars().all()
