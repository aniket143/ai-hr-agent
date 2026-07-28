from datetime import date, datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.attendance import Attendance
from app.schemas.attendance import AttendanceCreate, AttendanceResponse, AttendanceUpdate

router = APIRouter(prefix="/api/attendance", tags=["attendance"])


@router.get("/", response_model=list[AttendanceResponse])
async def list_attendance(
    employee_id: int | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
):
    query = select(Attendance)
    if employee_id:
        query = query.where(Attendance.employee_id == employee_id)
    if start_date:
        query = query.where(Attendance.date >= start_date)
    if end_date:
        query = query.where(Attendance.date <= end_date)
    query = query.offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


@router.post("/clock-in", response_model=AttendanceResponse, status_code=201)
async def clock_in(employee_id: int, db: AsyncSession = Depends(get_db)):
    today = date.today()
    existing = await db.execute(
        select(Attendance).where(Attendance.employee_id == employee_id, Attendance.date == today)
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Already clocked in today")

    attendance = Attendance(
        employee_id=employee_id,
        date=today,
        clock_in=datetime.now(),
        status="present",
    )
    db.add(attendance)
    await db.commit()
    await db.refresh(attendance)
    return attendance


@router.put("/clock-out/{attendance_id}", response_model=AttendanceResponse)
async def clock_out(attendance_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Attendance).where(Attendance.id == attendance_id))
    attendance = result.scalar_one_or_none()
    if not attendance:
        raise HTTPException(status_code=404, detail="Attendance record not found")
    if attendance.clock_out:
        raise HTTPException(status_code=400, detail="Already clocked out")

    attendance.clock_out = datetime.now()
    if attendance.clock_in:
        delta = attendance.clock_out - attendance.clock_in
        attendance.hours_worked = round(delta.total_seconds() / 3600, 2)

    await db.commit()
    await db.refresh(attendance)
    return attendance


@router.post("/", response_model=AttendanceResponse, status_code=201)
async def create_attendance(data: AttendanceCreate, db: AsyncSession = Depends(get_db)):
    attendance = Attendance(**data.model_dump())
    db.add(attendance)
    await db.commit()
    await db.refresh(attendance)
    return attendance


@router.put("/{attendance_id}", response_model=AttendanceResponse)
async def update_attendance(attendance_id: int, data: AttendanceUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Attendance).where(Attendance.id == attendance_id))
    attendance = result.scalar_one_or_none()
    if not attendance:
        raise HTTPException(status_code=404, detail="Attendance record not found")

    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(attendance, field, value)

    await db.commit()
    await db.refresh(attendance)
    return attendance
