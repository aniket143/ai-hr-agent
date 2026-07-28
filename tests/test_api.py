import pytest


@pytest.mark.asyncio
async def test_health(client):
    response = await client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"


@pytest.mark.asyncio
async def test_create_employee(client):
    employee_data = {
        "employee_id": "EMP-001",
        "first_name": "John",
        "last_name": "Doe",
        "email": "john.doe@test.com",
        "department": "engineering",
        "position": "Software Engineer",
        "salary": 95000,
        "hire_date": "2024-01-15",
    }
    response = await client.post("/api/employees/", json=employee_data)
    assert response.status_code == 201
    data = response.json()
    assert data["first_name"] == "John"
    assert data["department"] == "engineering"


@pytest.mark.asyncio
async def test_list_employees(client):
    response = await client.get("/api/employees/")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


@pytest.mark.asyncio
async def test_create_job_posting(client):
    job_data = {
        "title": "Senior Python Developer",
        "department": "Engineering",
        "description": "We are looking for a senior Python developer.",
        "requirements": "5+ years Python, FastAPI, SQLAlchemy",
        "salary_min": 100000,
        "salary_max": 150000,
        "location": "Remote",
    }
    response = await client.post("/api/recruitment/jobs", json=job_data)
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Senior Python Developer"


@pytest.mark.asyncio
async def test_chat_endpoint(client):
    response = await client.post("/api/chat/", json={"message": "Hello"})
    assert response.status_code == 200
    data = response.json()
    assert "response" in data
    assert len(data["response"]) > 0


@pytest.mark.asyncio
async def test_create_leave_request(client):
    emp_data = {
        "employee_id": "EMP-LV1",
        "first_name": "Jane",
        "last_name": "Leave",
        "email": "jane.leave@test.com",
        "department": "hr",
        "position": "HR Manager",
        "salary": 80000,
        "hire_date": "2024-01-01",
    }
    emp_response = await client.post("/api/employees/", json=emp_data)
    emp_id = emp_response.json()["id"]

    leave_data = {
        "employee_id": emp_id,
        "leave_type": "annual",
        "start_date": "2025-06-01",
        "end_date": "2025-06-05",
        "reason": "Family vacation",
    }
    response = await client.post("/api/leave/requests", json=leave_data)
    assert response.status_code == 201
    data = response.json()
    assert data["leave_type"] == "annual"
    assert data["status"] == "pending"


@pytest.mark.asyncio
async def test_create_and_get_employee(client):
    employee_data = {
        "employee_id": "EMP-002",
        "first_name": "Alice",
        "last_name": "Smith",
        "email": "alice.smith@test.com",
        "department": "marketing",
        "position": "Marketing Manager",
        "salary": 85000,
        "hire_date": "2024-03-01",
    }
    create_resp = await client.post("/api/employees/", json=employee_data)
    assert create_resp.status_code == 201
    emp_id = create_resp.json()["id"]

    get_resp = await client.get(f"/api/employees/{emp_id}")
    assert get_resp.status_code == 200
    assert get_resp.json()["email"] == "alice.smith@test.com"


@pytest.mark.asyncio
async def test_attendance_clock_in(client):
    emp_data = {
        "employee_id": "EMP-ATT1",
        "first_name": "Bob",
        "last_name": "Clock",
        "email": "bob.clock@test.com",
        "department": "engineering",
        "position": "Developer",
        "salary": 70000,
        "hire_date": "2024-02-01",
    }
    emp_resp = await client.post("/api/employees/", json=emp_data)
    emp_id = emp_resp.json()["id"]

    response = await client.post(f"/api/attendance/clock-in?employee_id={emp_id}")
    assert response.status_code == 201
    data = response.json()
    assert data["status"] == "present"
    assert data["clock_in"] is not None
