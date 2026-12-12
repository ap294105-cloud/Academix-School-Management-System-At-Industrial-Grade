# Academix — School Management System

Full-stack School Management System monorepo combining a Python FastAPI + SQLite backend with a React + TypeScript + Vite web application for administrators, teachers, students, and parents.

## Monorepo Structure

- [`apps/backend/`](./apps/backend/README.md) — Python FastAPI API (`app/main.py`, `app/auth.py`, `app/db.py`, and 9 domain routers under `app/routers/`) backed by SQLite with JWT auth, role-based access control, and audit logging.
- [`apps/web/`](./apps/web/README.md) — React + TypeScript + Vite frontend with role-specific portals (`AdminDashboard`, `TeacherDashboard`, `StudentDashboard`, `ParentDashboard`) and modular widgets for academics, finance, infrastructure, communications, and enterprise operations.
- `packages/common/` — Shared TypeScript types across workspaces.
- `scripts/` — Utility scripts for database checks and report generation.

## Quick Start

### 1. Backend API (`http://localhost:5000`)

```bash
cd apps/backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 5000
```

### 2. Web Client

```bash
npm install
npm run dev:web
```

Or run both services concurrently from the repository root:

```bash
npm run dev
```

## Key Modules

- **Academics & LMS**: Class rosters, attendance tracking, marks ledger, syllabus plans, plagiarism/text analytics, honor-roll leaderboard, quizzes, and library checkout/return workflows.
- **Finance & ERP**: Student fee invoices, payment receipts, financial summaries, waivers, faculty payroll, asset depreciation, procurement quotes, and expenses.
- **Enterprise & Infrastructure**: Leave approvals, lesson plans, maintenance tickets, cafeteria pre-orders, biometric CSV attendance imports, disciplinary incident tracking, IoT relay controls, parent-teacher meetings, and announcements.
- **Security & Governance**: Role-based JWT authentication, owner-scoped access checks on notifications, invoices, library checkouts, medical records, and dynamic RBAC policy management.

## Verification & Testing

```bash
# Backend unit tests (db helpers, auth parsing, router validation & authorization guards)
cd apps/backend
python -m unittest discover -s tests -v

# Verify SQLite database tables and row counts
python scripts/check_db.py

# Production web build
npm run build
```
