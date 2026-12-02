# Academix — School Management System

Academix is a role-based School Management System (SMS) monorepo providing portals for **Administrators**, **Teachers**, **Students**, and **Parents**, covering academic tracking, attendance, formative quizzes, digital library lending, fee billing & waivers, facility maintenance, campus telemetry, and an extensible module hub.

## Repository Structure

```text
.
├── apps/
│   ├── backend/          # Python FastAPI + SQLite API server (with Vercel entry)
│   │   ├── api/          # Serverless entry point (index.py)
│   │   ├── app/          # FastAPI app, auth, SQLite helpers, and domain routers
│   │   ├── prisma/       # SQLite database (dev.db)
│   │   └── requirements.txt
│   └── web/              # React + TypeScript + Vite frontend & Netlify/Drizzle server
│       ├── db/           # Drizzle ORM schema & Postgres connection
│       ├── netlify/      # Netlify Database SQL migrations
│       ├── server/       # Express + Drizzle API controllers and routes
│       ├── src/          # React pages, dashboards, and widgets
│       └── vite.config.ts
├── packages/
│   └── common/           # Shared TypeScript types
├── scripts/              # Verification and report-generation scripts
└── package.json          # npm workspace configuration & root scripts
```

## Tech Stack

- **Frontend:** React 18, TypeScript, Vite (`apps/web`)
- **Primary Backend:** Python FastAPI, SQLite, PyJWT, bcrypt (`apps/backend`)
- **Serverless / DB Adapter:** Express, Drizzle ORM, `@netlify/database`, `@netlify/server` (`apps/web/server`)

## Getting Started

### Prerequisites

- **Node.js** (v18+ recommended) and **npm**
- **Python** 3.10+ and **pip**

### 1. Install Dependencies

Install Node workspace dependencies from the repository root:

```bash
npm install
```

Install Python backend dependencies:

```bash
pip install -r apps/backend/requirements.txt
```

### 2. Configure Environment Variables

Optional environment variables:

- `JWT_SECRET` — Secret key used for signing and verifying JWT bearer tokens (defaults to a development fallback in `apps/backend/app/auth.py` and `apps/web/server/middleware/auth.ts`).
- `PORT` — Port for the Express server if running `apps/web/server/app.ts` directly (defaults to `5000`).

### 3. Run Locally

Start the Python FastAPI backend (listens on `http://localhost:5000`):

```bash
npm run dev:backend
```

Start the Vite React frontend (listens on `http://localhost:3000` and proxies `/api` requests to `http://localhost:5000`):

```bash
npm run dev:web
```

Or run both concurrently from the root:

```bash
npm run dev
```

### 4. Build the Frontend

```bash
npm run build
```

## Demo Role Accounts

The login screen (`apps/web/src/pages/Login.tsx`) includes quick-login buttons for the four seeded roles:

| Role | Email | Password |
| :--- | :--- | :--- |
| **Admin** | `admin@school.com` | `admin123` |
| **Teacher** | `teacher.john@school.com` | `teacher123` |
| **Student** | `student.alice@school.com` | `student123` |
| **Parent** | `parent@school.com` | `parent123` |

## Verification

Run the FastAPI endpoint verification suite (requires `apps/backend/requirements.txt` and `httpx` for `fastapi.testclient`):

```bash
python scripts/test_all_endpoints.py
```
