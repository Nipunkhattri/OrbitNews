"""
scheduler/news_pipeline.py — APScheduler background job.

Runs the full multi-agent news generation pipeline on a configurable interval.
APScheduler runs in-process — no Redis or separate workers needed.
"""

import asyncio
import logging
from datetime import datetime

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger

from config import settings
from database import AsyncSessionLocal
import models  # noqa — ensures all models are registered

logger = logging.getLogger(__name__)

# Global scheduler instance
scheduler = AsyncIOScheduler()

_pipeline_running = False  # Guard against overlapping runs


async def _run_pipeline_job():
    """
    The scheduled job. Runs one full pipeline cycle.
    Skips if a previous run is still in progress.
    """
    global _pipeline_running
    if _pipeline_running:
        logger.warning("⏭️ Pipeline already running — skipping this scheduled run")
        return

    _pipeline_running = True
    start = datetime.now()

    try:
        from agents.orchestrator import run_pipeline

        logger.info(f"⏰ Scheduled pipeline started at {start.strftime('%H:%M:%S')}")
        async with AsyncSessionLocal() as db:
            result = await run_pipeline(db)

        elapsed = (datetime.now() - start).total_seconds()
        logger.info(
            f"✅ Scheduled pipeline done — {result.get('published', 0)} articles "
            f"in {elapsed:.1f}s. Errors: {len(result.get('errors', []))}"
        )

    except Exception as e:
        logger.error(f"❌ Scheduled pipeline error: {e}", exc_info=True)

    finally:
        _pipeline_running = False


def start_scheduler():
    """
    Configures and starts the APScheduler.
    Call this from the FastAPI lifespan startup event.
    """
    interval_minutes = settings.pipeline_interval_minutes

    scheduler.add_job(
        _run_pipeline_job,
        trigger=IntervalTrigger(minutes=interval_minutes),
        id="news_pipeline",
        name="Samachar AI News Pipeline",
        replace_existing=True,
        max_instances=1,  # Never run more than 1 instance simultaneously
    )

    scheduler.start()

    hours = interval_minutes / 60
    if hours >= 1:
        interval_display = f"{hours:.1f} hours"
    else:
        interval_display = f"{interval_minutes} minutes"

    logger.info(
        f"Scheduler started — pipeline runs every {interval_display}. "
        f"Next run: {scheduler.get_job('news_pipeline').next_run_time}"
    )


def stop_scheduler():
    """Gracefully stops the scheduler. Call from FastAPI lifespan shutdown."""
    if scheduler.running:
        scheduler.shutdown(wait=False)
        logger.info("📅 Scheduler stopped")


async def trigger_pipeline_now() -> dict:
    """
    Manually trigger one pipeline run immediately.
    Used by an admin endpoint for testing.
    """
    from agents.orchestrator import run_pipeline
    async with AsyncSessionLocal() as db:
        return await run_pipeline(db)
