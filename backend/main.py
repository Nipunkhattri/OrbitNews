"""
main.py — FastAPI application entrypoint.

Wires together:
  - CORS middleware
  - App routers (news)
  - Static file serving (for generated images)
  - Lifespan handler (DB init + scheduler start/stop)
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from config import settings
from database import create_all_tables

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(name)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger(__name__)


# ── Lifespan (startup / shutdown) ─────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Runs on startup and shutdown."""
    # Import models so they're all registered with Base.metadata
    import models  # noqa

    logger.info("Creating database tables...")
    await create_all_tables()

    logger.info("Starting scheduler...")
    from scheduler.news_pipeline import start_scheduler
    start_scheduler()

    logger.info("Samachar AI backend ready!")
    yield  # ← server is running here

    # Shutdown
    logger.info("Shutting down scheduler...")
    from scheduler.news_pipeline import stop_scheduler
    stop_scheduler()


# ── FastAPI app ────────────────────────────────────────────────────────────────
app = FastAPI(
    title="Samachar AI",
    description="Fully autonomous AI-powered news platform",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)


# ── CORS ─────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Static files (AI-generated images) ───────────────────────────────────────
static_dir = Path(__file__).parent / "static"
static_dir.mkdir(exist_ok=True)
(static_dir / "images").mkdir(exist_ok=True)
app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")


# ── App routes ────────────────────────────────────────────────────────────────
from api.news import router as news_router

app.include_router(news_router)


# ── Health check ─────────────────────────────────────────────────────────────
@app.get("/health", tags=["health"])
async def health():
    return {"status": "ok", "service": "Samachar AI Backend"}


# ── Dev: instant pipeline trigger (no auth) ───────────────────────────────────
@app.post("/dev/pipeline/run", tags=["dev"], summary="Trigger pipeline immediately (dev only)")
async def dev_trigger_pipeline():
    """Triggers one full pipeline run right now — no auth required. Remove in production."""
    try:
        from scheduler.news_pipeline import trigger_pipeline_now
        result = await trigger_pipeline_now()
        return {"status": "completed", "result": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
