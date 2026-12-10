import logging
import os

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.db import get_db
from app.routers import academic, ai_appstore, auth, dashboard, ecosystem, enterprise, finance, infrastructure, phases

logger = logging.getLogger("academix.main")

app = FastAPI(title="Academix School Management System API (Python)")

_raw_origins = os.environ.get("CORS_ORIGINS", "").strip()
_allowed_origins = [o.strip() for o in _raw_origins.split(",") if o.strip()] if _raw_origins else ["*"]
_allow_credentials = _allowed_origins != ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=_allowed_origins,
    allow_credentials=_allow_credentials,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(HTTPException)
async def http_exception_handler(_request: Request, exc: HTTPException):
    return JSONResponse(status_code=exc.status_code, content={"error": str(exc.detail)})


@app.exception_handler(Exception)
async def unhandled_exception_handler(_request: Request, exc: Exception):
    logger.exception("Unhandled exception while processing request")
    return JSONResponse(status_code=500, content={"error": "Internal server error"})


@app.get("/api/health")
def health_check():
    try:
        with get_db() as conn:
            conn.execute("SELECT 1").fetchone()
        return {"status": "ok", "runtime": "python-fastapi", "database": "connected"}
    except Exception:
        logger.exception("Database health check failed")
        return JSONResponse(
            status_code=503,
            content={"status": "degraded", "runtime": "python-fastapi", "database": "unavailable"},
        )


app.include_router(auth.router)
app.include_router(dashboard.router)
app.include_router(academic.router)
app.include_router(finance.router)
app.include_router(enterprise.router)
app.include_router(infrastructure.router)
app.include_router(ai_appstore.router)
app.include_router(phases.router)
app.include_router(ecosystem.router)
