"""Mail account service: multi-account CRUD + status."""
from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import MailAccount


def list_accounts(db: Session, user_id: int) -> list[MailAccount]:
    return list(
        db.execute(
            select(MailAccount)
            .where(MailAccount.user_id == user_id)
            .order_by(MailAccount.created_at.asc())
        ).scalars().all()
    )


def get_account(db: Session, account_id: int) -> MailAccount | None:
    return db.get(MailAccount, account_id)


def create_account(db: Session, user_id: int, data: dict) -> MailAccount:
    account = MailAccount(
        user_id=user_id,
        email_address=data["email_address"],
        imap_host=data["imap_host"],
        imap_port=data.get("imap_port", 993),
        imap_password=data.get("imap_password", ""),
        smtp_host=data.get("smtp_host"),
        smtp_port=data.get("smtp_port", 587),
        smtp_password=data.get("smtp_password"),
        is_active=data.get("is_active", True),
    )
    db.add(account)
    db.commit()
    db.refresh(account)
    return account


def update_account(db: Session, account: MailAccount, data: dict) -> MailAccount:
    for field in (
        "email_address", "imap_host", "imap_port", "imap_password",
        "smtp_host", "smtp_port", "smtp_password", "is_active",
    ):
        if field in data:
            setattr(account, field, data[field])
    db.commit()
    db.refresh(account)
    return account


def delete_account(db: Session, account: MailAccount) -> None:
    db.delete(account)
    db.commit()


def mark_synced(db: Session, account: MailAccount) -> None:
    account.last_synced_at = datetime.utcnow()
    db.commit()
