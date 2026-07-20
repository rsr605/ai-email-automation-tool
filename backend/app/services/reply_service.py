"""Reply service: send/mark replies and update email status."""
from __future__ import annotations

import logging
from datetime import datetime
from typing import Optional

from sqlalchemy.orm import Session

from app.models import Email, FollowUp, Reply

logger = logging.getLogger("app.services.reply")


def send_reply(db: Session, reply: Reply) -> Email:
    """
    Mark a reply as sent/used. Updates the parent email status to 'responded',
    records response time, and cancels pending follow-ups.
    """
    reply.used = True
    reply.sent_at = datetime.utcnow()

    email = reply.email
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
    logger.info("Reply %s sent for email %s", reply.id, email.id)
    return email
