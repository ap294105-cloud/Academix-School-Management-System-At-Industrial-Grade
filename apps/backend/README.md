# Academix Backend API (FastAPI + SQLite)

Python FastAPI backend powering the Academix School Management System, using SQLite with role-based JWT authentication and audit logging.

## Environment Variables

| Variable | Purpose | Default |
| --- | --- | --- |
| `JWT_SECRET` | HMAC-SHA256 signing key for Bearer JWT access tokens | Development fallback key (set explicitly in production) |
| `CORS_ORIGINS` | Comma-separated allowed browser origins (enables credentialed CORS when set) | `*` (`allow_credentials=False`) |
| `VERCEL` | Copies bundled SQLite DB to `/tmp/dev.db` on read-only serverless runtimes | _(unset)_ |

## API Modules (`app/routers/`)

- **`GET /api/health`** — Database connectivity probe (`200` `{"status": "ok", ...}` or `503` `{"status": "degraded", ...}`).
- **`auth.py`** — `/api/auth/login`, `/api/auth/me`, `/api/notifications`, `/api/notifications/{notif_id}/read` (owner-scoped).
- **`dashboard.py`** — Role-aware `/api/dashboard/stats` for `ADMIN`, `TEACHER`, `STUDENT`, and `PARENT`.
- **`academic.py`** — Classes, attendance, marks, syllabi, plagiarism analytics, leaderboard, quizzes, and library book checkouts/returns.
- **`finance.py`** — Student fee invoices (role/ownership-scoped), payments, summaries, fee waivers, payroll, asset depreciation, and procurement quotes.
- **`enterprise.py`** — Faculty leave requests, lesson plans, facility maintenance tickets, cafeteria pre-orders, events, and expenses.
- **`infrastructure.py`** — Biometric CSV import, disciplinary incidents, IoT relay telemetry/controls, emergency broadcasts, parent-teacher meetings, consultation teacher listing (`/api/comms/teachers`), and announcements.
- **`ai_appstore.py`** — EduOS AppStore package install/config/compile and AI Director execution/audit endpoints.
- **`phases.py`** — Student medical records (staff/owner-scoped), resource requisitions, faculty development credits, and RBAC policy matrix.
- **`ecosystem.py`** — Ecosystem module telemetry, validated actions, and record creation with audit trails.

Interactive OpenAPI docs are served at `/docs`.

## Running Locally

```bash
cd apps/backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 5000
```

## Running Unit Tests

Test suites under `tests/` cover database/auth helpers (`test_db_and_auth.py`), router guards (`test_router_guards.py`), infrastructure and dashboard stats (`test_infrastructure_and_dashboard.py`), academics and finance (`test_academic_and_finance.py`), and enterprise, phases, AI, and ecosystem endpoints (`test_enterprise_phases_ai.py`).

```bash
cd apps/backend
python -m unittest discover -s tests -v
```
