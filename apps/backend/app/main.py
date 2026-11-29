from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.db import get_db
from app.routers import academic, ai_appstore, auth, dashboard, ecosystem, enterprise, finance, infrastructure, phases

app = FastAPI(title="Academix School Management System API (Python)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(HTTPException)
async def http_exception_handler(_request: Request, exc: HTTPException):
    return JSONResponse(status_code=exc.status_code, content={"error": str(exc.detail)})


@app.exception_handler(Exception)
async def unhandled_exception_handler(_request: Request, exc: Exception):
    return JSONResponse(status_code=500, content={"error": f"Internal server error: {exc}"})


@app.get("/api/health")
def health_check():
    try:
        with get_db() as conn:
            conn.execute("SELECT 1").fetchone()
        return {"status": "ok", "runtime": "python-fastapi", "database": "connected"}
    except Exception as exc:
        return JSONResponse(status_code=500, content={"status": "error", "error": str(exc)})


app.include_router(auth.router)
app.include_router(dashboard.router)
app.include_router(academic.router)
app.include_router(finance.router)
app.include_router(enterprise.router)
app.include_router(infrastructure.router)
app.include_router(ai_appstore.router)
app.include_router(phases.router)
app.include_router(ecosystem.router)
