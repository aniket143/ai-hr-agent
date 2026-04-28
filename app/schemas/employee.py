from datetime import date, datetime

from pydantic import BaseModel

from app.models.employee import Department, EmploymentStatus


class EmployeeCreate(BaseModel):
    employee_id: str
    first_name: str
    last_name: str
    email: str
    phone: str | None = None
    department: Department
    position: str
    salary: float
    hire_date: date
    status: EmploymentStatus = EmploymentStatus.ACTIVE
    manager_id: int | None = None


class EmployeeUpdate(BaseModel):
    first_name: str | None = None
    last_name: str | None = None
    email: str | None = None
    phone: str | None = None
    department: Department | None = None
    position: str | None = None
    salary: float | None = None
    status: EmploymentStatus | None = None
    manager_id: int | None = None


class EmployeeResponse(BaseModel):
    id: int
    employee_id: str
    first_name: str
    last_name: str
    email: str
    phone: str | None = None
    department: Department
    position: str
    salary: float
    hire_date: date
    status: EmploymentStatus
    manager_id: int | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None

    model_config = {"from_attributes": True}
