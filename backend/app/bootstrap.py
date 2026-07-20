"""Seed default categories during startup/migration."""
from __future__ import annotations

import logging

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Category

logger = logging.getLogger("app.bootstrap")

DEFAULT_CATEGORIES = [
    ("work", "Work", "Work-related emails: projects, meetings, deliverables."),
    ("personal", "Personal", "Personal communications from friends and family."),
    ("billing", "Billing", "Invoices, receipts, payments, subscriptions."),
    ("support", "Support", "Customer support, help requests, bug reports."),
    ("marketing", "Marketing", "Promotions, newsletters, sales offers."),
    ("social", "Social", "Social network notifications and invitations."),
    ("security", "Security", "Security alerts, verifications, password resets."),
    ("other", "Other", "Uncategorized emails."),
]


def seed_categories(db: Session) -> int:
    existing = {row[0] for row in db.execute(select(Category.name)).all()}
    inserted = 0
    for name, label, description in DEFAULT_CATEGORIES:
        if name in existing:
            continue
        db.add(Category(name=name, label=label, description=description))
        inserted += 1
    if inserted:
        db.commit()
        logger.info("Seeded %d categories", inserted)
    return inserted
