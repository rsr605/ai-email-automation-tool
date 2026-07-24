"""Auto-draft service: pre-generates AI reply drafts for incoming emails."""
from __future__ import annotations

import logging
from datetime import datetime
from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai.ghostwriter import generate_voice_matched_reply
from app.ai.reply_engine import generate_replies
from app.config import settings
from app.models import Email, Reply, UserSettings

logger = logging.getLogger("app.services.auto_draft")


def generate_auto_drafts(db: Session, *, max_emails: int = 10) -> int:
    """Generate auto-drafts for pending emails that don't have any draft yet.
    Returns count of drafts generated.
    """
    # Find pending emails with no replies and no auto-draft
    pending_emails = db.execute(
        select(Email)
        .where(Email.status.in_(["pending", "analyzed"]))
        .where(Email.is_archived == False)  # noqa: E712
        .where(Email.auto_drafted_at.is_(None))
        .order_by(Email.priority_score.desc(), Email.received_at.desc())
        .limit(max_emails)
    ).scalars().all()

    count = 0
    for email in pending_emails:
        # Get user settings for voice profile
        user_settings = db.execute(
            select(UserSettings).where(UserSettings.user_id == email.user_id)
        ).scalars().first()

        voice_profile = user_settings.voice_profile if user_settings else None
        tone = user_settings.default_tone if user_settings else "professional"

        draft_body = None
        if voice_profile:
            draft_body = generate_voice_matched_reply(
                email_subject=email.subject or "",
                email_body=email.body[:1500],
                email_sender=email.sender,
                voice_profile=voice_profile,
                tone=tone,
            )

        if not draft_body:
            # Fallback to standard reply engine
            replies = generate_replies(
                subject=email.subject or "",
                body=email.body[:1500],
                sender=email.sender,
                tones=[tone],
            )
            if replies:
                draft_body = replies[0][0]

        if draft_body:
            reply = Reply(
                email_id=email.id,
                body=draft_body,
                tone=tone,
                ai_used=True,
                is_auto_draft=True,
            )
            db.add(reply)
            email.auto_drafted_at = datetime.utcnow()
            count += 1
            logger.info("Auto-draft generated for email %d", email.id)

    if count:
        db.commit()
    return count
