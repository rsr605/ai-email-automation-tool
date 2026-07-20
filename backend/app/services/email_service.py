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
from app.config import settings
from app.models import Category, Email, FollowUp, Reply

logger = logging.getLogger("app.services.email")


def list_emails(
    db: Session,
    *,
    category: Optional[str] = None,
    urgency: Optional[str] = None,
    status: Optional[str] = None,
    q: Optional[str] = None,
    since: Optional[str] = None,
    until: Optional[str] = None,
    keywords: Optional[list[str]] = None,
    page: int = 1,
    size: int = 20,
) -> tuple[list[Email], int]:
    """List emails with filters. Returns (items, total).

    `since`/`until` are ISO date strings (YYYY-MM-DD) filtering received_at.
    `keywords` is a list of terms matched (OR semantics) across subject/body/sender.
    `q` is the legacy single-substring search.
    """
    stmt = select(Email)
    count_stmt = select(func.count(Email.id))

    if category:
        stmt = stmt.join(Category, Email.category_id == Category.id).where(Category.name == category)
        count_stmt = count_stmt.join(Category, Email.category_id == Category.id).where(Category.name == category)
    if urgency:
        stmt = stmt.where(Email.urgency == urgency)
        count_stmt = count_stmt.where(Email.urgency == urgency)
    if status:
        stmt = stmt.where(Email.status == status)
        count_stmt = count_stmt.where(Email.status == status)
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

    total = db.execute(count_stmt).scalar_one()
    stmt = stmt.order_by(desc(Email.received_at)).offset((page - 1) * size).limit(size)
    items = list(db.execute(stmt).scalars().unique().all())
    return items, total


def search_emails(
    db: Session,
    filters: "SearchFilters",
) -> tuple[list[Email], int, bool]:
    """Run an AI-parsed search. Returns (items, total, ai_used)."""
    items, total = list_emails(
        db,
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
    )
    db.add(email)
    db.commit()
    db.refresh(email)
    return email


def analyze_email(db: Session, email: Email) -> dict:
    """
    Categorize + generate replies + schedule follow-up if needed.
    Returns {category_name, urgency, entities, ai_used, replies_created}.
    Idempotent: re-analyzing replaces prior replies and reschedules follow-ups.
    """
    # 1. Categorize
    category_name, urgency, entities, ai_used = categorize(email.subject or "", email.body or "")
    category_row = db.execute(
        select(Category).where(Category.name == category_name)
    ).scalar_one_or_none()
    # If unknown category name, default to 'other'
    if category_row is None:
        category_row = db.execute(select(Category).where(Category.name == "other")).scalar_one()

    email.category_id = category_row.id
    email.urgency = urgency
    email.entities = entities
    email.ai_used = ai_used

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
    logger.info("Analyzed email %s -> category=%s urgency=%s ai=%s", email.id, category_name, urgency, ai_used)
    return {
        "category_name": category_name,
        "urgency": urgency,
        "entities": entities,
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
