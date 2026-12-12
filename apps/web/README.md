# Academix Web Workspace (`apps/web`)

React + TypeScript + Vite frontend for the Academix School Management System, alongside the legacy/Netlify Express + Drizzle server adapters.

## Architecture

- **`src/App.tsx`** — Root shell handling JWT session persistence (`sms_token` in `localStorage`), theme toggling, multi-language localization (`EN`, `ES`, `FR`, `DE`), notification polling, AI Advisor drawer, and role-based dashboard routing.
- **`src/pages/`** — Role-specific portals:
  - `Login.tsx` — Credential sign-in and demo role quick-login buttons.
  - `AdminDashboard.tsx` — Command center, audit logs, classes, financial ledger, maintenance tickets, and enterprise consoles.
  - `TeacherDashboard.tsx` — Attendance marking, grading, leave requests, lesson plans, and faculty tools.
  - `StudentDashboard.tsx` — Student overview, grades & plagiarism scanner, cafeteria orders, library, and quizzes.
  - `ParentDashboard.tsx` — Multi-child switcher, bus GPS view, invoices/payments, medical card, consultations, and PTA board.
- **`src/components/`** — Modular feature widgets (`AcademicWidgets.tsx`, `FinancialWidgets.tsx`, `InfrastructureWidgets.tsx`, `CommsWidgets.tsx`, `AIDirectorConsole.tsx`, `AppStoreHub.tsx`, `EcosystemModuleModal.tsx`, `EnterpriseSuiteModal.tsx`, and `Phase2Widgets.tsx`–`Phase7Widgets.tsx`).
- **`server/` & `db/`** — Express application (`server/app.ts`), JWT auth middleware (`server/middleware/auth.ts`), Prisma-compatible Drizzle wrapper (`server/db.ts`), and Netlify Postgres schema/migrations (`db/schema.ts`, `netlify/database/migrations/`).

## Local Development

The Vite dev server runs on port `3000` and proxies `/api/*` requests to `http://localhost:5000` (see `vite.config.ts`).

```bash
# From the repository root
npm install
npm run dev:web
```

## Production Build & Typechecking

`tsconfig.json` enforces `strict`, `noUnusedLocals`, `noUnusedParameters`, and `noFallthroughCasesInSwitch`.

```bash
# From the repository root
npm run build
```
