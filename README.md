Live link:https://stacklabs-lh71uc5os-bavaji12.vercel.app/admin
# Stacklab Flow — Employee Project & Task Management System

Production-quality full-stack Employee Project and Task Management System built with **FastAPI**, **SQLAlchemy 2.0**, **PostgreSQL**, **Alembic**, **APScheduler**, **React**, **Vite**, **Tailwind CSS**, and **Recharts**.

---

## 1. Project Overview

Stacklab Flow enables organizations to manage employees, internal projects, task lifecycles, deadlines, in-app notifications, audit trails, automated overdue detection, optimistic concurrency control, and real-time analytics.

## 2. Key Features

- **Role-Based Access Control (RBAC):** Server-side enforcement for `ADMIN`, `MANAGER`, and `EMPLOYEE` roles.
- **Project & Task Lifecycle:** `TODO → IN_PROGRESS → REVIEW → COMPLETED` with automatic `completed_at` timestamps.
- **Optimistic Locking:** `version`-based atomic updates returning `HTTP 409 Conflict` on stale writes.
- **Automated Overdue Detection:** APScheduler background job that identifies overdue tasks and emits idempotent notifications and audit logs.
- **Real-Time Analytics:** SQL-aggregated metrics and Recharts visualizations for status, priority, employee workload, and completion rates.
- **Audit & Notifications:** Full `activity_logs` trail and per-user notification inbox.

## 3. Technology Stack

- **Backend:** Python 3.11+, FastAPI, SQLAlchemy 2.0, Pydantic v2, PostgreSQL, Alembic, BCrypt, PyJWT, APScheduler
- **Frontend:** React 18, Vite, Tailwind CSS v4, React Router v6, Axios, Recharts, Lucide Icons
- **Testing:** Pytest, FastAPI `TestClient`, SQLite in-memory test isolation
- **Deployment:** Docker & Docker Compose

## 4. Architecture & Folder Structure

```text
stacklabs/
├── backend/
│   ├── alembic/
│   ├── app/
│   │   ├── core/          # config, security, dependencies, permissions, exceptions
│   │   ├── database/      # SQLAlchemy engine, Base, session
│   │   ├── jobs/          # APScheduler overdue_checker
│   │   ├── middleware/    # centralized error handler
│   │   ├── models/        # User, Project, Task, Notification, ActivityLog
│   │   ├── routers/       # auth, users, projects, tasks, notifications, activity, analytics
│   │   ├── schemas/       # Pydantic v2 request/response schemas
│   │   ├── services/      # business logic & transaction boundaries
│   │   ├── tests/         # 17 automated unit & integration tests
│   │   ├── utils/         # pagination, datetime helpers, seed script
│   │   └── main.py
│   ├── .env.example
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── context/
│   │   ├── layouts/
│   │   ├── pages/         # All 14 SaaS pages
│   │   ├── services/
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── .env.example
│   ├── Dockerfile
│   └── package.json
├── docker-compose.yml
├── postman_collection.json
└── README.md
```

## 5. Database Schema & Relationships

- **`users`:** `id`, `full_name`, `email` (unique), `hashed_password`, `role`, `is_active`, `created_at`, `updated_at`
- **`projects`:** `id`, `name`, `description`, `manager_id` (FK `users.id`), `start_date`, `end_date`, `status`, `created_at`, `updated_at`
- **`tasks`:** `id`, `title`, `description`, `project_id` (FK `projects.id`), `assignee_id` (FK `users.id`), `created_by` (FK `users.id`), `deadline`, `priority`, `status`, `completed_at`, `version`, `created_at`, `updated_at`
- **`notifications`:** `id`, `user_id` (FK `users.id`), `title`, `message`, `notification_type`, `is_read`, `created_at`
- **`activity_logs`:** `id`, `actor_id` (FK `users.id`), `task_id` (FK `tasks.id`), `project_id` (FK `projects.id`), `action`, `description`, `old_value` (JSON), `new_value` (JSON), `created_at`

## 6. Prerequisites & Environment Configuration

- Python 3.11+
- Node.js 20+
- PostgreSQL 16+ (or Docker)

Copy environment templates:
```bash
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
```

## 7. Database Creation & Migrations

```bash
psql -U postgres -c "CREATE DATABASE stacklabs_db;"
cd backend
alembic upgrade head
```

## 8. Running Locally

### Backend
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate  |  macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python -m app.utils.seed
uvicorn app.main:app --reload --port 8000
```
Swagger UI: `http://localhost:8000/docs`

### Frontend
```bash
cd frontend
npm install
npm run dev
```
Frontend URL: `http://localhost:5173`

### Docker Compose
```bash
docker compose up --build
```

## 9. Role Permissions Matrix

| Capability | ADMIN | MANAGER | EMPLOYEE |
|---|---|---|---|
| Manage Users (Create / Deactivate) | Yes | No | No |
| Create / Archive Projects | Yes | Own Projects | No |
| Create & Assign Tasks | Yes | Own Projects | No |
| Update Task Status | Yes | Own Projects | Assigned Tasks Only |
| View Analytics | Yes | Yes | No |
| View Notifications | Own | Own | Own |

## 10. Optimistic Locking (Concurrency Control)

Every task starts at `version = 1`. Clients send the last-read `version` on `PUT /api/tasks/{id}` and `PATCH /api/tasks/{id}/status`. The backend executes an atomic conditional SQL update:
```sql
UPDATE tasks SET ..., version = version + 1 WHERE id = :id AND version = :expected_version
```
If zero rows match, a concurrent modification occurred and the API returns **HTTP 409 Conflict**, prompting the UI to refresh the task before retrying.

## 11. Automated Overdue Checker

`app/jobs/overdue_checker.py` runs via APScheduler (`max_instances=1`) at `OVERDUE_CHECK_INTERVAL_MINUTES`. It scans non-completed tasks with `deadline < now` and writes a single `TASK_OVERDUE` notification and `ActivityLog` entry per task, skipping tasks already notified.

## 12. Testing

```bash
cd backend
pytest -v
```
Tests cover authentication, RBAC permissions, project/task workflows, optimistic locking (`409 Conflict`), analytics accuracy, and idempotent overdue automation.

## 13. Sample Demonstration Credentials

All seeded local accounts use password `Password@123`:
- **Admin:** `admin@stacklab.dev`
- **Manager 1:** `manager1@stacklab.dev`
- **Manager 2:** `manager2@stacklab.dev`
- **Employee 1:** `employee1@stacklab.dev`
- **Employee 2:** `employee2@stacklab.dev`
- **Employee 3:** `employee3@stacklab.dev`

## 14. Scaling to ~1,000 Simultaneous Users

*(Note: This architecture is designed for horizontal scalability; no formal load test has been executed in this workspace.)*

- **Stateless API Instances:** JWT authentication keeps FastAPI workers stateless behind an NGINX / AWS ALB load balancer running multiple Uvicorn/Gunicorn workers.
- **Database Connection Pooling:** SQLAlchemy `pool_size` + PgBouncer transaction pooling prevents PostgreSQL connection exhaustion.
- **Indexing & Query Optimization:** Composite indexes on `(project_id, status)`, `(assignee_id, status)`, `(deadline, status)`, and `(user_id, is_read)` keep list and analytics queries fast.
- **Redis Caching:** Cache read-heavy `/api/analytics/*` responses with short TTLs (30–60s) invalidated on task writes.
- **Dedicated Worker for Background Jobs:** Move APScheduler out of web replicas into a single dedicated worker (or Celery/RQ beat) so multiple API replicas do not run duplicate overdue scans.
- **Observability:** Structured JSON logs, Prometheus `/metrics`, and slow-query logging in PostgreSQL.
