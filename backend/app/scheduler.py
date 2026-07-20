"""In-process background scheduler for follow-up checks + optional IMAP polling."""
from __future__ import annotations

import asyncio
import logging

from app.database import SessionLocal
from app.services import followup_service

logger = logging.getLogger("app.scheduler")

_task: asyncio.Task | None = None


async def _scheduler_loop():
    """Run periodic checks every 5 minutes."""
    # First run after 30s startup grace period
    await asyncio.sleep(30)
    while True:
        try:
            db = SessionLocal()
            try:
                flipped = followup_service.process_overdue(db)
                if flipped:
                    logger.info("Scheduler: marked %d follow-ups overdue", flipped)
            finally:
                db.close()
        except Exception as exc:  # pragma: no cover - defensive
            logger.warning("Scheduler cycle failed: %s", exc)
        await asyncio.sleep(300)  # 5 min


def start_scheduler():
    """Start the background scheduler task (idempotent)."""
    global _task
    if _task is not None and not _task.done():
        return
    try:
        _task = asyncio.create_task(_scheduler_loop())
        logger.info("Scheduler started")
    except RuntimeError:
        # No running loop (e.g. during sync tests) — skip.
        logger.info("No event loop; scheduler not started")


def stop_scheduler():
    global _task
    if _task is not None and not _task.done():
        _task.cancel()
    _task = None
