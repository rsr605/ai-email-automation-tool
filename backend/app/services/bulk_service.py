"""Bulk operations service: batch categorize, archive, snooze, assign."""
from __future__ import annotations

import logging
from datetime import datetime, timedelta
from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Category, Email

logger = logging.getLogger("app.services.bulk")


def bulk_archive(db: Session, email_ids: list[int], user_id: int) -> int:
    count = 0
    for eid in email_ids:
        em = db.get(Email, eid)
        if em and (em.user_id == user_id or em.user_id is None):
            em.is_archived = True
            count += 1
    if count:
        db.commit()
    return count


def bulk_unarchive(db: Session, email_ids: list[int], user_id: int) -> int:
    count = 0
    for eid in email_ids:
        em = db.get(Email, eid)
        if em and (em.user_id == user_id or em.user_id is None):
            em.is_archived = False
            count += 1
    if count:
        db.commit()
    return count


def bulk_snooze(db: Session, email_ids: list[int], hours: int, user_id: int) -> int:
    count = 0
    snooze_until = datetime.utcnow() + timedelta(hours=hours)
    for eid in email_ids:
        em = db.get(Email, eid)
        if em and (em.user_id == user_id or em.user_id is None):
            em.snoozed_until = snooze_until
            count += 1
    if count:
        db.commit()
    return count


def bulk_unsnooze(db: Session, email_ids: list[int], user_id: int) -> int:
    count = 0
    for eid in email_ids:
        em = db.get(Email, eid)
        if em and (em.user_id == user_id or em.user_id is None):
            em.snoozed_until = None
            count += 1
    if count:
        db.commit()
    return count


def bulk_categorize(db: Session, email_ids: list[int], category_name: str, user_id: int) -> int:
    cat = db.execute(
        select(Category).where(Category.name == category_name)
    ).scalar_one_or_none()
    if not cat:
        return 0
    count = 0
    for eid in email_ids:
        em = db.get(Email, eid)
        if em and (em.user_id == user_id or em.user_id is None):
            em.category_id = cat.id
            count += 1
    if count:
        db.commit()
    return count


def bulk_set_urgency(db: Session, email_ids: list[int], urgency: str, user_id: int) -> int:
    count = 0
    for eid in email_ids:
        em = db.get(Email, eid)
        if em and (em.user_id == user_id or em.user_id is None):
            em.urgency = urgency
            count += 1
    if count:
        db.commit()
    return count


def bulk_assign(db: Session, email_ids: list[int], assigned_to: int, user_id: int) -> int:
    count = 0
    for eid in email_ids:
        em = db.get(Email, eid)
        if em and (em.user_id == user_id or em.user_id is None):
            em.assigned_to = assigned_to
            count += 1
    if count:
        db.commit()
    return count


def bulk_set_status(db: Session, email_ids: list[int], status: str, user_id: int) -> int:
    count = 0
    for eid in email_ids:
        em = db.get(Email, eid)
        if em and (em.user_id == user_id or em.user_id is None):
            em.status = status
            count += 1
    if count:
        db.commit()
    return count


def bulk_delete(db: Session, email_ids: list[int], user_id: int) -> int:
    count = 0
    for eid in email_ids:
        em = db.get(Email, eid)
        if em and (em.user_id == user_id or em.user_id is None):
            db.delete(em)
            count += 1
    if count:
        db.commit()
    return count
