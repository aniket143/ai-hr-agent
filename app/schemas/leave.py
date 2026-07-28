from datetime import date, datetime

from pydantic import BaseModel

from app.models.leave import LeaveStatus, LeaveType


class LeaveRequestCreate(BaseModel):
    employee_id: int
    leave_type: LeaveType
    start_date: date
    end_date: date
    reason: str | None = None


class LeaveRequestUpdate(BaseModel):
    status: LeaveStatus
    reviewed_by: int | None = None
    review_notes: str | None = None


class LeaveRequestResponse(BaseModel):
    id: int
    employee_id: int
    leave_type: LeaveType
    start_date: date
    end_date: date
    reason: str | None = None
    status: LeaveStatus
    reviewed_by: int | None = None
    review_notes: str | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None

    model_config = {"from_attributes": True}


class LeaveBalanceResponse(BaseModel):
    id: int
    employee_id: int
    leave_type: LeaveType
    year: int
    total_days: int
    used_days: int
    remaining_days: int

    model_config = {"from_attributes": True}
