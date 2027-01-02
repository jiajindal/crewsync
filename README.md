# CrewSync

CrewSync helps university students run group assignments. Students upload an
assignment, divide the work, and let CrewSync handle reminders and progress
updates through university email.

**Status:** in development. The frontend, API and database are connected.
Accounts, teams, tasks and emails are not built yet.

## Architecture

```mermaid
flowchart LR
    student["Student's browser"] --> react["React + Vite"]
    react -->|"/api requests"| api["FastAPI"]
    api -->|"SQLAlchemy"| db[("PostgreSQL")]
    api -.->|"planned"| resend["Resend email"]
    api -.->|"planned"| claude["Claude API"]
```

In development, Vite forwards `/api` requests to FastAPI, so the browser only
talks to one address.

## Run it locally

You need Python 3.11+, Node.js 22.12+ and Docker Desktop.

### 1. Database

```bash
cp .env.example .env
docker compose up -d --wait
```

### 2. Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m alembic upgrade head
python -m uvicorn app.main:app --reload
```

The API docs are at http://127.0.0.1:8000/docs.

### 3. Frontend

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173.

## Health check

`GET /health` returns `200` when the API can reach PostgreSQL and `503` when it
cannot.