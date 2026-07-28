from datetime import date, datetime

from pydantic import BaseModel


class AttendanceCreate(BaseModel):
    employee_id: int
    date: date
    clock_in: datetime | None = None
    clock_out: datetime | None = None
    status: str = "present"
    notes: str | None = None


class AttendanceUpdate(BaseModel):
    clock_out: datetime | None = None
    hours_worked: float | None = None
    status: str | None = None
    notes: str | None = None


class AttendanceResponse(BaseModel):
    id: int
    employee_id: int
    date: date
    clock_in: datetime | None = None
    clock_out: datetime | None = None
    hours_worked: float | None = None
    status: str
    notes: str | None = None
    created_at: datetime | None = None

    model_config = {"from_attributes": True}
