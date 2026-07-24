"""Reply service: send/mark replies, schedule, and update email status."""
from __future__ import annotations

import logging
from datetime import datetime
from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Email, FollowUp, Reply
from app.services.smtp_client import send_email as smtp_send

logger = logging.getLogger("app.services.reply")


def send_reply(db: Session, reply: Reply, edited_body: Optional[str] = None) -> tuple[bool, str]:
    """
    Mark a reply as sent/used. Updates the parent email status to 'responded',
    records response time, and cancels pending follow-ups.

    If `edited_body` is provided, it replaces the stored draft body before sending.
    If SMTP is configured, attempts to actually send the email.

    Returns (delivered: bool, method: str) where method is "smtp" or "marked".
    """
    # Apply edited body if provided
    if edited_body is not None and edited_body.strip():
        reply.body = edited_body.strip()

    reply.used = True
    reply.sent_at = datetime.utcnow()

    email = reply.email

    # Attempt SMTP delivery
    delivered = False
    method = "marked"
    if email.sender:
        # Reply subject: prefix "Re:" if not already
        subject = email.subject or ""
        if not subject.lower().startswith("re:"):
            subject = f"Re: {subject}"
        delivered = smtp_send(
            to_addr=email.sender,
            subject=subject,
            body=reply.body,
            reply_to_message_id=email.message_id,
        )
        if delivered:
            method = "smtp"
            logger.info("Reply %s sent via SMTP to %s", reply.id, email.sender)
        else:
            logger.info("Reply %s marked as sent (SMTP unavailable)", reply.id)

    reply.delivered = delivered

    if email.status != "closed":
        email.status = "responded"
    if email.responded_at is None:
        email.responded_at = datetime.utcnow()

    # Cancel any pending follow-ups — they're no longer needed
    for fu in email.follow_ups:
        if fu.status == "pending":
            fu.status = "done"

    db.commit()
    db.refresh(reply)
    db.refresh(email)
    logger.info("Reply %s sent for email %s (delivered=%s)", reply.id, email.id, delivered)
    return delivered, method


def schedule_reply(db: Session, reply: Reply, scheduled_at: datetime, edited_body: Optional[str] = None) -> Reply:
    """Schedule a reply for future sending."""
    if edited_body is not None and edited_body.strip():
        reply.body = edited_body.strip()
    reply.is_scheduled = True
    reply.scheduled_at = scheduled_at
    db.commit()
    db.refresh(reply)
    logger.info("Reply %s scheduled for %s", reply.id, scheduled_at)
    return reply


def dispatch_scheduled_replies(db: Session) -> int:
    """Find and send all scheduled replies whose time has arrived. Returns count sent."""
    now = datetime.utcnow()
    pending = list(db.execute(
        select(Reply).where(Reply.is_scheduled == True).where(Reply.scheduled_at <= now).where(Reply.used == False)  # noqa: E712
    ).scalars().all())

    sent_count = 0
    for reply in pending:
        try:
            send_reply(db, reply)
            reply.is_scheduled = False
            db.commit()
            sent_count += 1
        except Exception as exc:  # pragma: no cover
            logger.warning("Failed to dispatch scheduled reply %s: %s", reply.id, exc)
    return sent_count
