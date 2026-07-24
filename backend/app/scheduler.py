"""In-process background scheduler for periodic tasks."""
from __future__ import annotations

import asyncio
import logging

from app.database import SessionLocal
from app.services import followup_service, notification_service, reply_service
from app.models import FollowUp

from sqlalchemy import select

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
                # 1. Process overdue follow-ups
                flipped = followup_service.process_overdue(db)
                if flipped:
                    logger.info("Scheduler: marked %d follow-ups overdue", flipped)

                # 2. Dispatch scheduled replies
                sent = reply_service.dispatch_scheduled_replies(db)
                if sent:
                    logger.info("Scheduler: dispatched %d scheduled replies", sent)

                # 3. Generate notifications for newly-overdue follow-ups
                _notify_overdue_followups(db)

                # 4. Generate auto-drafts for pending emails
                from app.services import auto_draft_service
                drafted = auto_draft_service.generate_auto_drafts(db, max_emails=5)
                if drafted:
                    logger.info("Scheduler: auto-drafted %d replies", drafted)

                # 5. Dispatch sequence steps that are due
                _dispatch_sequence_steps(db)

            finally:
                db.close()
        except Exception as exc:  # pragma: no cover - defensive
            logger.warning("Scheduler cycle failed: %s", exc)
        await asyncio.sleep(300)  # 5 min


def _dispatch_sequence_steps(db) -> None:
    """Process due sequence enrollments and dispatch their next step."""
    from app.services import sequence_service
    try:
        due = sequence_service.get_due_enrollments(db)
        for enrollment, sequence, step in due:
            # Log the step dispatch
            logger.info(
                "Sequence step: seq=%s step=%s -> %s",
                sequence.id, step.step_order, enrollment.contact_email,
            )
            # Advance the enrollment
            sequence_service.advance_enrollment(db, enrollment, sequence)
    except Exception as exc:  # pragma: no cover
        logger.warning("Sequence dispatch failed: %s", exc)


def _notify_overdue_followups(db) -> None:
    """Create notifications for follow-ups that just became overdue."""
    overdue = list(db.execute(
        select(FollowUp).where(FollowUp.status == "overdue")
    ).scalars().all())
    for fu in overdue:
        if fu.email and fu.email.user_id:
            # Check if we already notified (title contains email id)
            from app.models import Notification
            existing = db.execute(
                select(Notification)
                .where(Notification.user_id == fu.email.user_id)
                .where(Notification.type == "followup_overdue")
                .where(Notification.related_email_id == fu.email.id)
            ).first()
            if not existing:
                notification_service.create_notification(
                    db,
                    fu.email.user_id,
                    type="followup_overdue",
                    title="Follow-up overdue",
                    message=f"Follow-up for \"{fu.email.subject or '(no subject)'}\" is now overdue.",
                    related_email_id=fu.email.id,
                )
                logger.info("Created overdue notification for email %s", fu.email.id)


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
