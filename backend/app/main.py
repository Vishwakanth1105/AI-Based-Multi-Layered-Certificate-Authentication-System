import logging
from contextlib import asynccontextmanager

from dotenv import load_dotenv  # type: ignore
from fastapi import FastAPI, Request  # type: ignore
from fastapi.middleware.cors import CORSMiddleware  # type: ignore
from fastapi.responses import JSONResponse  # type: ignore
from sqlalchemy import text  # type: ignore

from app.core.config import BASE_DIR, settings

# Layered env loading: backend/.env (CWD) first, project-root .env as fallback.
# load_dotenv does not override already-set vars, so precedence is:
# real environment > backend/.env > root .env
load_dotenv()
load_dotenv(BASE_DIR.parent / ".env")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    from app.db.session import engine

    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        logger.info("Database connection verified (%s)", engine.url.render_as_string(hide_password=True))
    except Exception:
        logger.exception("Database connection FAILED - check DATABASE_URL")
    yield


# Import after settings are loaded so models bind to the configured engine.
from app.api import admin, auth, certificates, reports, verify  # noqa: E402
from app.db.base import Base  # noqa: E402
from app.db.session import engine  # noqa: E402

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="AI-Based Multi-Layer Certificate Verification System",
    version=settings.VERSION,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled exception on %s %s", request.method, request.url.path)
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


@app.get("/")
async def root():
    return {
        "name": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "status": "running",
        "message": "AI-Based Multi-Layer Certificate Verification System",
    }


@app.get("/health")
async def health_check():
    from app.db.session import engine
    from app.services import verification

    db_ok = True
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
    except Exception:
        db_ok = False

    return {
        "status": "healthy" if db_ok else "degraded",
        "database": "connected" if db_ok else "unavailable",
        "ai_available": verification.AI_AVAILABLE,
    }


app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
app.include_router(certificates.router, prefix="/certificates", tags=["Certificates"])
app.include_router(verify.router, prefix="/verify", tags=["Verification"])
app.include_router(reports.router, prefix="/reports", tags=["Reports"])
app.include_router(admin.router, prefix="/admin", tags=["Admin"])


if __name__ == "__main__":
    import uvicorn  # type: ignore

    uvicorn.run("app.main:app", host=settings.BACKEND_HOST, port=settings.BACKEND_PORT, reload=True)
