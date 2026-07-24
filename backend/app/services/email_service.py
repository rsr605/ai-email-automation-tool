"""Email service: CRUD + analyze orchestration."""
from __future__ import annotations

import logging
from datetime import datetime, timedelta
from typing import Optional

from sqlalchemy import desc, func, or_, select
from sqlalchemy.orm import Session

from app.ai.categorizer import categorize
from app.ai.reply_engine import generate_replies
from app.ai.search_parser import SearchFilters, llm_available
from app.ai.summarizer import detect_intent, summarize
from app.ai.priority_scorer import score_email
from app.config import settings
from app.models import Category, Email, FollowUp, Reply
from app.services import automation_service, contact_service, notification_service

logger = logging.getLogger("app.services.email")


def list_emails(
    db: Session,
    *,
    user_id: Optional[int] = None,
    category: Optional[str] = None,
    urgency: Optional[str] = None,
    status: Optional[str] = None,
    q: Optional[str] = None,
    thread_id: Optional[str] = None,
    since: Optional[str] = None,
    until: Optional[str] = None,
    keywords: Optional[list[str]] = None,
    page: int = 1,
    size: int = 20,
    include_archived: bool = False,
    show_snoozed: bool = False,
) -> tuple[list[Email], int]:
    """List emails with filters. Returns (items, total).

    `user_id` filters to a specific user's emails.
    `since`/`until` are ISO date strings (YYYY-MM-DD) filtering received_at.
    `keywords` is a list of terms matched (OR semantics) across subject/body/sender.
    `q` is the legacy single-substring search.
    `include_archived` if False, excludes archived emails.
    `show_snoozed` if False, excludes emails whose snooze hasn't expired.
    """
    stmt = select(Email)
    count_stmt = select(func.count(Email.id))

    if user_id is not None:
        stmt = stmt.where(Email.user_id == user_id)
        count_stmt = count_stmt.where(Email.user_id == user_id)

    if category:
        stmt = stmt.join(Category, Email.category_id == Category.id).where(Category.name == category)
        count_stmt = count_stmt.join(Category, Email.category_id == Category.id).where(Category.name == category)
    if urgency:
        stmt = stmt.where(Email.urgency == urgency)
        count_stmt = count_stmt.where(Email.urgency == urgency)
    if status:
        stmt = stmt.where(Email.status == status)
        count_stmt = count_stmt.where(Email.status == status)
    if thread_id:
        stmt = stmt.where(Email.thread_id == thread_id)
        count_stmt = count_stmt.where(Email.thread_id == thread_id)
    if q:
        like = f"%{q}%"
        cond = or_(Email.subject.ilike(like), Email.body.ilike(like), Email.sender.ilike(like))
        stmt = stmt.where(cond)
        count_stmt = count_stmt.where(cond)
    if keywords:
        # OR semantics across each keyword
        kw_conds = []
        for kw in keywords:
            like_kw = f"%{kw}%"
            kw_conds.append(or_(Email.subject.ilike(like_kw), Email.body.ilike(like_kw), Email.sender.ilike(like_kw)))
        if kw_conds:
            kw_cond = or_(*kw_conds)
            stmt = stmt.where(kw_cond)
            count_stmt = count_stmt.where(kw_cond)
    if since:
        try:
            since_dt = datetime.fromisoformat(since)
            stmt = stmt.where(Email.received_at >= since_dt)
            count_stmt = count_stmt.where(Email.received_at >= since_dt)
        except ValueError:
            pass
    if until:
        try:
            # End-of-day inclusive
            until_dt = datetime.fromisoformat(until) + timedelta(days=1)
            stmt = stmt.where(Email.received_at < until_dt)
            count_stmt = count_stmt.where(Email.received_at < until_dt)
        except ValueError:
            pass

    # Archive filter
    if not include_archived:
        stmt = stmt.where(Email.is_archived == False)  # noqa: E712
        count_stmt = count_stmt.where(Email.is_archived == False)  # noqa: E712

    # Snooze filter: hide snoozed emails until their time arrives
    if not show_snoozed:
        now = datetime.utcnow()
        snooze_cond = or_(Email.snoozed_until.is_(None), Email.snoozed_until <= now)
        stmt = stmt.where(snooze_cond)
        count_stmt = count_stmt.where(snooze_cond)

    total = db.execute(count_stmt).scalar_one()
    stmt = stmt.order_by(desc(Email.received_at)).offset((page - 1) * size).limit(size)
    items = list(db.execute(stmt).scalars().unique().all())
    return items, total


def search_emails(
    db: Session,
    filters: "SearchFilters",
    user_id: Optional[int] = None,
) -> tuple[list[Email], int, bool]:
    """Run an AI-parsed search. Returns (items, total, ai_used)."""
    items, total = list_emails(
        db,
        user_id=user_id,
        category=filters.category,
        urgency=filters.urgency,
        status=filters.status,
        keywords=filters.keywords or None,
        since=filters.since,
        until=filters.until,
        page=1,
        size=min(filters.limit, 50),
    )
    return items, total, llm_available()


def get_email(db: Session, email_id: int) -> Optional[Email]:
    return db.get(Email, email_id)


def create_email(db: Session, data: dict) -> Email:
    email = Email(
        message_id=data.get("message_id"),
        sender=data["sender"],
        recipient=data.get("recipient"),
        subject=data.get("subject"),
        body=data["body"],
        received_at=data.get("received_at") or datetime.utcnow(),
        status="pending",
        user_id=data.get("user_id"),
    )
    db.add(email)
    db.commit()
    db.refresh(email)

    # Generate notification for new email
    if email.user_id:
        try:
            notification_service.create_notification(
                db,
                email.user_id,
                type="new_email",
                title="New email received",
                message=f"From {email.sender}: {email.subject or '(no subject)'}",
                related_email_id=email.id,
            )
        except Exception as exc:  # pragma: no cover
            logger.warning("Failed to create new-email notification: %s", exc)

    return email


def analyze_email(db: Session, email: Email) -> dict:
    """
    Categorize + generate replies + schedule follow-up if needed.
    Returns {category_name, urgency, entities, ai_used, replies_created, sentiment}.
    Idempotent: re-analyzing replaces prior replies and reschedules follow-ups.
    """
    # 1. Categorize (now returns sentiment too)
    category_name, urgency, entities, sentiment, ai_used = categorize(email.subject or "", email.body or "")
    category_row = db.execute(
        select(Category).where(Category.name == category_name)
    ).scalar_one_or_none()
    # If unknown category name, default to 'other'
    if category_row is None:
        category_row = db.execute(select(Category).where(Category.name == "other")).scalar_one()

    email.category_id = category_row.id
    email.urgency = urgency
    email.entities = entities
    email.sentiment = sentiment
    email.ai_used = ai_used

    # 1b. Detect sender intent
    try:
        intent, intent_ai = detect_intent(email.subject or "", email.body or "")
        email.intent = intent
        if intent_ai:
            email.ai_used = True
    except Exception as exc:  # pragma: no cover
        logger.warning("Intent detection failed for email %s: %s", email.id, exc)

    # 1c. Generate AI summary
    try:
        summary_text, summary_ai = summarize(email.subject or "", email.body or "")
        email.ai_summary = summary_text
        if summary_ai:
            email.ai_used = True
    except Exception as exc:  # pragma: no cover
        logger.warning("Summarize failed for email %s: %s", email.id, exc)

    # 1d. Auto-assign thread ID (normalize subject)
    if not email.thread_id:
        email.thread_id = _compute_thread_id(email.subject or "", email.sender or "")

    # 1e. Compute priority score
    try:
        score, _reason = score_email(
            sender=email.sender or "",
            subject=email.subject or "",
            body=email.body or "",
            urgency=urgency,
            sentiment=sentiment,
            intent=email.intent,
        )
        email.priority_score = score
    except Exception as exc:  # pragma: no cover
        logger.warning("Priority scoring failed for email %s: %s", email.id, exc)

    # 1f. Extract/update contact
    if email.user_id:
        contact_service.auto_extract_from_email(db, email.user_id, email)

    # 2. Generate replies — replace previous unsent replies
    db.execute(
        select(Reply).where(Reply.email_id == email.id).where(Reply.used == False)  # noqa: E712
    )
    for r in list(db.execute(select(Reply).where(Reply.email_id == email.id).where(Reply.used == False)).scalars().all()):
        db.delete(r)

    drafts = generate_replies(
        email.subject or "",
        email.body or "",
        email.sender,
        category=category_name,
        urgency=urgency,
    )
    for body_text, tone, draft_ai_used in drafts:
        db.add(Reply(
            email_id=email.id,
            body=body_text,
            tone=tone,
            ai_used=draft_ai_used,
        ))

    # 3. Schedule follow-up if the email likely needs a reply
    _schedule_followup(db, email, urgency)

    if email.status == "pending":
        email.status = "analyzed"

    db.commit()
    db.refresh(email)

    # 4. Apply automation rules (after categorization so conditions can match)
    try:
        automation_service.apply_rules_to_email(db, email)
    except Exception as exc:  # pragma: no cover
        logger.warning("Automation rules failed for email %s: %s", email.id, exc)

    # 5. Fire webhooks
    try:
        _fire_webhooks(db, email, event="email_analyzed")
    except Exception as exc:  # pragma: no cover
        logger.warning("Webhook dispatch failed for email %s: %s", email.id, exc)

    logger.info("Analyzed email %s -> category=%s urgency=%s sentiment=%s ai=%s", email.id, category_name, urgency, sentiment, ai_used)
    return {
        "category_name": category_name,
        "urgency": urgency,
        "entities": entities,
        "sentiment": sentiment,
        "intent": email.intent,
        "ai_summary": email.ai_summary,
        "priority_score": email.priority_score,
        "ai_used": ai_used,
        "replies_created": len(drafts),
    }


def _schedule_followup(db: Session, email: Email, urgency: str) -> None:
    """Create a follow-up reminder; urgency scales the delay."""
    # Cancel existing pending follow-ups first
    existing = list(db.execute(
        select(FollowUp).where(FollowUp.email_id == email.id).where(FollowUp.status == "pending")
    ).scalars().all())
    for fu in existing:
        fu.status = "cancelled"

    delay_hours = settings.followup_delay_hours
    if urgency == "urgent":
        delay_hours = max(2, delay_hours // 6)
    elif urgency == "high":
        delay_hours = max(8, delay_hours // 2)

    due_at = datetime.utcnow() + timedelta(hours=delay_hours)
    db.add(FollowUp(
        email_id=email.id,
        due_at=due_at,
        status="pending",
        notes=f"Auto-scheduled follow-up (urgency={urgency})",
    ))


import hashlib
import re

def _compute_thread_id(subject: str, sender: str) -> str:
    """Compute a thread ID by normalizing the subject line."""
    # Strip Re:, Fwd:, etc.
    clean = re.sub(r'^(re|fwd|fw|aw|wg)\s*:\s*', '', subject.strip(), flags=re.IGNORECASE)
    clean = re.sub(r'\s+', ' ', clean).strip().lower()
    if not clean:
        clean = "(no subject)"
    # Extract email domain from sender for grouping
    email_match = re.search(r'<([^>]+)>', sender) or re.search(r'[\w.+-]+@[\w-]+\.[\w.]+', sender)
    if email_match:
        # group(1) exists for the first pattern (has capture group), group(0) for the second
        raw = email_match.group(1) if email_match.lastindex else email_match.group(0)
        domain = raw.split('@')[-1]
    else:
        domain = sender
    return hashlib.md5(f"{domain}:{clean}".encode()).hexdigest()[:16]


def _fire_webhooks(db: Session, email: Email, event: str = "email_analyzed") -> None:
    """Dispatch webhook notifications for an event. Fire-and-forget (no retry)."""
    from app.models import Webhook
    webhooks = list(db.execute(
        select(Webhook).where(Webhook.is_active == True)  # noqa: E712
    ).scalars().all())
    if not webhooks:
        return
    import httpx
    payload = {
        "event": event,
        "email_id": email.id,
        "subject": email.subject,
        "sender": email.sender,
        "category": email.category.name if email.category else None,
        "urgency": email.urgency,
        "sentiment": email.sentiment,
    }
    for wh in webhooks:
        if event not in (wh.events or []) and "all" not in (wh.events or []):
            continue
        try:
            headers = {"Content-Type": "application/json"}
            if wh.secret:
                headers["X-Webhook-Secret"] = wh.secret
            httpx.post(wh.url, json=payload, headers=headers, timeout=5.0)
            logger.info("Webhook fired: %s -> %s", event, wh.url)
        except Exception as exc:  # pragma: no cover
            logger.warning("Webhook delivery to %s failed: %s", wh.url, exc)
