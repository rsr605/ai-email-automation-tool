"""Follow-up service: list, update, and process overdue reminders."""
from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import FollowUp

VALID_STATUSES = ("pending", "sent", "done", "overdue", "cancelled")


def list_followups(db: Session, status: Optional[str] = None) -> list[FollowUp]:
    stmt = select(FollowUp)
    if status:
        stmt = stmt.where(FollowUp.status == status)
    else:
        stmt = stmt.where(FollowUp.status.in_(("pending", "overdue", "sent")))
    stmt = stmt.order_by(FollowUp.due_at.asc())
    return list(db.execute(stmt).scalars().all())


def update_status(db: Session, followup: FollowUp, new_status: str, notes: Optional[str] = None) -> FollowUp:
    if new_status not in VALID_STATUSES:
        raise ValueError(f"Invalid follow-up status: {new_status}")
    followup.status = new_status
    if notes is not None:
        followup.notes = notes
    db.commit()
    db.refresh(followup)
    return followup


def process_overdue(db: Session) -> int:
    """Mark pending follow-ups past their due_at as overdue. Returns count flipped."""
    now = datetime.utcnow()
    pending = list(db.execute(
        select(FollowUp).where(FollowUp.status == "pending").where(FollowUp.due_at < now)
    ).scalars().all())
    flipped = 0
    for fu in pending:
        fu.status = "overdue"
        flipped += 1
    if flipped:
        db.commit()
    return flipped
