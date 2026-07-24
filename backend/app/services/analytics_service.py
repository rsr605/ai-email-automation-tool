"""Analytics service: compute dashboard metrics live."""
from __future__ import annotations

from datetime import datetime, timedelta
from statistics import median
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Category, Email


def _percentile(values: list[float], pct: float) -> Optional[float]:
    if not values:
        return None
    s = sorted(values)
    k = (len(s) - 1) * (pct / 100.0)
    f = int(k)
    c = min(f + 1, len(s) - 1)
    if f == c:
        return s[f]
    return s[f] + (s[c] - s[f]) * (k - f)


def compute_analytics(db: Session, *, days: int = 30, user_id: Optional[int] = None) -> dict:
    """Compute the analytics dashboard payload over the last `days` days."""
    since = datetime.utcnow() - timedelta(days=days)

    base_filter = Email.received_at >= since
    user_filter = Email.user_id == user_id if user_id is not None else None

    def _user_query(stmt):
        if user_filter is not None:
            stmt = stmt.where(user_filter)
        return stmt.where(base_filter)

    total = db.execute(
        _user_query(select(func.count(Email.id)))
    ).scalar_one()

    responded = db.execute(
        _user_query(
            select(func.count(Email.id)).where(Email.status.in_(("responded", "closed")))
        )
    ).scalar_one()

    pending = db.execute(
        _user_query(
            select(func.count(Email.id)).where(Email.status.in_(("pending", "analyzed")))
        )
    ).scalar_one()

    # Response times (in hours) for emails that have been responded to
    resp_stmt = (
        select(Email.responded_at, Email.received_at)
        .where(Email.responded_at.isnot(None))
        .where(base_filter)
    )
    if user_filter is not None:
        resp_stmt = resp_stmt.where(user_filter)
    resp_rows = db.execute(resp_stmt).all()
    response_hours = [
        (r.responded_at - r.received_at).total_seconds() / 3600.0
        for r in resp_rows
        if r.responded_at and r.received_at and r.responded_at > r.received_at
    ]

    avg_h = (sum(response_hours) / len(response_hours)) if response_hours else None
    med_h = median(response_hours) if response_hours else None
    p90_h = _percentile(response_hours, 90)

    # Breakdowns
    by_category = _category_breakdown(db, since, user_id)
    by_urgency = _simple_breakdown(db, Email.urgency, since, user_id)
    by_status = _simple_breakdown(db, Email.status, since, user_id)
    by_sentiment = _sentiment_breakdown(db, since, user_id)

    # Volume trend (per day)
    volume_trend = _daily_counts(db, since, user_id)

    # Response-time trend (avg per day)
    response_time_trend = _daily_response_times(db, since, user_id)

    resolution_rate = (responded / total) if total else 0.0

    return {
        "total_emails": total,
        "responded_count": responded,
        "pending_count": pending,
        "average_response_hours": round(avg_h, 2) if avg_h is not None else None,
        "median_response_hours": round(med_h, 2) if med_h is not None else None,
        "p90_response_hours": round(p90_h, 2) if p90_h is not None else None,
        "resolution_rate": round(resolution_rate, 4),
        "by_category": by_category,
        "by_urgency": by_urgency,
        "by_status": by_status,
        "by_sentiment": by_sentiment,
        "volume_trend": volume_trend,
        "response_time_trend": response_time_trend,
    }


def _category_breakdown(db: Session, since, user_id=None):
    stmt = (
        select(func.coalesce(Category.name, "uncategorized").label("name"), func.count(Email.id))
        .select_from(Email)
        .outerjoin(Category, Email.category_id == Category.id)
        .where(Email.received_at >= since)
    )
    if user_id is not None:
        stmt = stmt.where(Email.user_id == user_id)
    rows = db.execute(stmt.group_by("name")).all()
    return {r[0]: r[1] for r in rows}


def _simple_breakdown(db: Session, col, since, user_id=None):
    stmt = select(col, func.count(Email.id)).where(Email.received_at >= since)
    if user_id is not None:
        stmt = stmt.where(Email.user_id == user_id)
    rows = db.execute(stmt.group_by(col)).all()
    return {str(r[0]): r[1] for r in rows}


def _sentiment_breakdown(db: Session, since, user_id=None):
    stmt = (
        select(func.coalesce(Email.sentiment, "unanalyzed").label("sentiment"), func.count(Email.id))
        .where(Email.received_at >= since)
    )
    if user_id is not None:
        stmt = stmt.where(Email.user_id == user_id)
    rows = db.execute(stmt.group_by("sentiment")).all()
    return {str(r[0]): r[1] for r in rows}


def _daily_counts(db: Session, since, user_id=None):
    stmt = select(func.date(Email.received_at).label("d"), func.count(Email.id)).where(Email.received_at >= since)
    if user_id is not None:
        stmt = stmt.where(Email.user_id == user_id)
    rows = db.execute(stmt.group_by("d").order_by("d")).all()
    return [{"date": str(r[0]), "count": r[1]} for r in rows]


def _daily_response_times(db: Session, since, user_id=None):
    """Avg response time per day, computed in Python (DB-agnostic)."""
    stmt = (
        select(func.date(Email.responded_at).label("d"), Email.responded_at, Email.received_at)
        .where(Email.responded_at.isnot(None))
        .where(Email.received_at >= since)
    )
    if user_id is not None:
        stmt = stmt.where(Email.user_id == user_id)
    rows = db.execute(stmt.order_by("d")).all()
    # Group by date and compute average hours
    by_date: dict[str, list[float]] = {}
    for r in rows:
        if not r.responded_at or not r.received_at or r.responded_at <= r.received_at:
            continue
        date_key = str(r[0])
        hours = (r.responded_at - r.received_at).total_seconds() / 3600.0
        by_date.setdefault(date_key, []).append(hours)
    return [
        {"date": d, "avg_hours": round(sum(vals) / len(vals), 2) if vals else None}
        for d, vals in sorted(by_date.items())
    ]
