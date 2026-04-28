# AI HR Agent - Intelligent HR Management Software

An AI-powered HR Management System with an intelligent agent that helps with employee management, leave tracking, recruitment, attendance, performance reviews, and more.

## Features

- **Employee Management** — Full CRUD operations for employee records with department filtering
- **Leave Management** — Submit, approve, and reject leave requests with balance tracking
- **Recruitment** — Job posting management, applicant tracking, and AI-powered resume screening
- **Attendance Tracking** — Clock in/out with hours worked calculation
- **Performance Reviews** — Create reviews with AI-generated summaries and goal tracking
- **AI HR Assistant** — Natural language chatbot for HR policy questions, onboarding help, and general HR queries

## Tech Stack

- **Backend:** Python, FastAPI, SQLAlchemy (async), SQLite
- **Frontend:** HTML, CSS, JavaScript (vanilla)
- **AI:** OpenAI GPT (gpt-4o-mini by default)
- **Database:** SQLite with async support via aiosqlite

## Quick Start

### Prerequisites

- Python 3.11+
- [uv](https://docs.astral.sh/uv/) (recommended) or pip

### Installation

```bash
# Clone the repository
git clone <repo-url>
cd ai-hr-agent

# Install dependencies
uv sync

# Copy environment config
cp .env.example .env

# (Optional) Add your OpenAI API key to .env for AI features
# The app works without it using built-in fallback responses
```

### Running the Server

```bash
# Start the development server
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Visit [http://localhost:8000](http://localhost:8000) to access the HR dashboard.

### API Documentation

Once the server is running, visit:
- Swagger UI: [http://localhost:8000/docs](http://localhost:8000/docs)
- ReDoc: [http://localhost:8000/redoc](http://localhost:8000/redoc)

## API Endpoints

| Module | Endpoint | Description |
|--------|----------|-------------|
| Employees | `GET/POST /api/employees/` | List/create employees |
| Employees | `GET/PUT/DELETE /api/employees/{id}` | Get/update/delete employee |
| Leave | `GET/POST /api/leave/requests` | List/create leave requests |
| Leave | `PUT /api/leave/requests/{id}` | Approve/reject leave |
| Recruitment | `GET/POST /api/recruitment/jobs` | List/create job postings |
| Recruitment | `GET/POST /api/recruitment/applicants` | List/create applicants |
| Recruitment | `POST /api/recruitment/applicants/{id}/screen` | AI resume screening |
| Attendance | `POST /api/attendance/clock-in` | Clock in |
| Attendance | `PUT /api/attendance/clock-out/{id}` | Clock out |
| Reviews | `GET/POST /api/reviews/` | List/create reviews |
| Reviews | `POST /api/reviews/{id}/ai-summary` | Generate AI summary |
| Chat | `POST /api/chat/` | Chat with AI assistant |
| Health | `GET /health` | Health check |

## Project Structure

```
ai-hr-agent/
├── app/
│   ├── models/         # SQLAlchemy database models
│   ├── schemas/        # Pydantic request/response schemas
│   ├── routers/        # FastAPI route handlers
│   ├── services/       # Business logic & AI agent
│   ├── static/         # Frontend assets (CSS, JS)
│   ├── templates/      # HTML templates
│   ├── config.py       # App configuration
│   ├── database.py     # Database setup
│   └── main.py         # FastAPI application entry point
├── tests/              # Test suite
├── pyproject.toml      # Project dependencies
├── .env.example        # Environment config template
└── README.md
```

## AI Features

The AI agent provides:
1. **HR Chatbot** — Answer policy questions, onboarding guidance, leave info
2. **Resume Screening** — Score applicants against job requirements (0-100)
3. **Review Summaries** — Auto-generate performance review summaries

> **Note:** AI features require an OpenAI API key. Without one, the system uses built-in fallback responses.

## Development

```bash
# Install dev dependencies
uv sync --extra dev

# Run linter
uv run ruff check .

# Run formatter
uv run ruff format .

# Run tests
uv run pytest
```

## License

MIT
