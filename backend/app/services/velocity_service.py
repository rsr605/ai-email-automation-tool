"""Velocity metrics: emails processed, response time, inbox zero streaks, time saved."""
from __future__ import annotations

from datetime import datetime, timedelta
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Email, Reply, User, UserSettings


def get_velocity_metrics(db: Session, *, user_id: int) -> dict:
    """Compute velocity metrics for a user."""
    now = datetime.utcnow()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    week_ago = now - timedelta(days=7)
    month_ago = now - timedelta(days=30)

    # Emails processed today (responded or closed)
    processed_today = db.execute(
        select(func.count(Email.id))
        .where(Email.user_id == user_id)
        .where(Email.status.in_(["responded", "closed"]))
        .where(Email.responded_at >= today_start)
    ).scalar_one()

    # Emails processed this week
    processed_week = db.execute(
        select(func.count(Email.id))
        .where(Email.user_id == user_id)
        .where(Email.status.in_(["responded", "closed"]))
        .where(Email.responded_at >= week_ago)
    ).scalar_one()

    # Average response time (received_at → responded_at) for last 30 days
    responded_emails = db.execute(
        select(Email.received_at, Email.responded_at)
        .where(Email.user_id == user_id)
        .where(Email.status == "responded")
        .where(Email.responded_at >= month_ago)
    ).all()

    if responded_emails:
        total_minutes = 0.0
        count = 0
        for row in responded_emails:
            if row.received_at and row.responded_at:
                delta = row.responded_at - row.received_at
                total_minutes += delta.total_seconds() / 60.0
                count += 1
        avg_response_minutes = total_minutes / count if count > 0 else None
    else:
        avg_response_minutes = None

    # Currently pending
    pending = db.execute(
        select(func.count(Email.id))
        .where(Email.user_id == user_id)
        .where(Email.status.in_(["pending", "analyzed"]))
        .where(Email.is_archived == False)  # noqa: E712
    ).scalar_one()

    # Inbox zero check (no pending non-archived emails)
    inbox_zero = pending == 0

    # AI replies used (auto-drafts accepted)
    ai_replies_used = db.execute(
        select(func.count(Reply.id))
        .join(Email, Reply.email_id == Email.id)
        .where(Email.user_id == user_id)
        .where(Reply.ai_used == True)  # noqa: E712
        .where(Reply.used == True)  # noqa: E712
        .where(Reply.created_at >= week_ago)
    ).scalar_one()

    # Auto-drafts generated
    auto_drafts = db.execute(
        select(func.count(Reply.id))
        .join(Email, Reply.email_id == Email.id)
        .where(Email.user_id == user_id)
        .where(Reply.is_auto_draft == True)  # noqa: E712
        .where(Reply.created_at >= week_ago)
    ).scalar_one()

    # Priority distribution
    priority_buckets = {"critical": 0, "high": 0, "medium": 0, "low": 0}
    emails = db.execute(
        select(Email.priority_score)
        .where(Email.user_id == user_id)
        .where(Email.is_archived == False)  # noqa: E712
        .where(Email.status.in_(["pending", "analyzed"]))
    ).scalars().all()
    for score in emails:
        if score >= 80:
            priority_buckets["critical"] += 1
        elif score >= 60:
            priority_buckets["high"] += 1
        elif score >= 30:
            priority_buckets["medium"] += 1
        else:
            priority_buckets["low"] += 1

    # Streak: consecutive days with at least one email processed
    streak = _compute_streak(db, user_id, now)

    # Estimated time saved: each AI reply saves ~3 minutes
    time_saved_minutes = ai_replies_used * 3

    return {
        "processed_today": processed_today,
        "processed_this_week": processed_week,
        "avg_response_minutes": round(avg_response_minutes, 1) if avg_response_minutes else None,
        "pending_count": pending,
        "inbox_zero": inbox_zero,
        "ai_replies_used": ai_replies_used,
        "auto_drafts_generated": auto_drafts,
        "priority_buckets": priority_buckets,
        "streak_days": streak,
        "time_saved_minutes": time_saved_minutes,
    }


def _compute_streak(db: Session, user_id: int, now: datetime) -> int:
    """Compute consecutive days with at least one email responded to."""
    streak = 0
    day = now
    for _ in range(365):  # cap at 1 year
        day_start = day.replace(hour=0, minute=0, second=0, microsecond=0)
        day_end = day_start + timedelta(days=1)
        count = db.execute(
            select(func.count(Email.id))
            .where(Email.user_id == user_id)
            .where(Email.status.in_(["responded", "closed"]))
            .where(Email.responded_at >= day_start)
            .where(Email.responded_at < day_end)
        ).scalar_one()
        if count > 0:
            streak += 1
            day = day_start - timedelta(days=1)
        else:
            break
    return streak
