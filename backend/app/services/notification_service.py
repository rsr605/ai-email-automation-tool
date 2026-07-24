"""Notification service: create, list, mark-read."""
from __future__ import annotations

from typing import Optional

from sqlalchemy import select, update, func
from sqlalchemy.orm import Session

from app.models import Notification


def list_notifications(
    db: Session, user_id: int, unread_only: bool = False, limit: int = 50
) -> list[Notification]:
    stmt = select(Notification).where(Notification.user_id == user_id)
    if unread_only:
        stmt = stmt.where(Notification.is_read == False)  # noqa: E712
    stmt = stmt.order_by(Notification.created_at.desc()).limit(limit)
    return list(db.execute(stmt).scalars().all())


def get_unread_count(db: Session, user_id: int) -> int:
    return db.execute(
        select(func.count(Notification.id))
        .where(Notification.user_id == user_id)
        .where(Notification.is_read == False)  # noqa: E712
    ).scalar_one()


def create_notification(
    db: Session,
    user_id: int,
    *,
    type: str,
    title: str,
    message: str,
    related_email_id: Optional[int] = None,
) -> Notification:
    notif = Notification(
        user_id=user_id,
        type=type,
        title=title,
        message=message,
        related_email_id=related_email_id,
    )
    db.add(notif)
    db.commit()
    db.refresh(notif)
    return notif


def mark_read(db: Session, notification_id: int) -> bool:
    notif = db.get(Notification, notification_id)
    if not notif:
        return False
    notif.is_read = True
    db.commit()
    return True


def mark_all_read(db: Session, user_id: int) -> int:
    result = db.execute(
        update(Notification)
        .where(Notification.user_id == user_id)
        .where(Notification.is_read == False)  # noqa: E712
        .values(is_read=True)
    )
    db.commit()
    return result.rowcount
