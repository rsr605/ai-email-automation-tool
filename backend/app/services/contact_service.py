"""Contact service: CRUD + auto-extract from emails."""
from __future__ import annotations

import re
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Contact, Email

_EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")


def list_contacts(db: Session, user_id: int, q: Optional[str] = None) -> list[Contact]:
    stmt = select(Contact).where(Contact.user_id == user_id)
    if q:
        like = f"%{q}%"
        stmt = stmt.where(
            (Contact.email.ilike(like))
            | (Contact.name.ilike(like))
            | (Contact.company.ilike(like))
        )
    stmt = stmt.order_by(Contact.name.asc())
    return list(db.execute(stmt).scalars().all())


def get_contact(db: Session, contact_id: int) -> Contact | None:
    return db.get(Contact, contact_id)


def get_or_create_contact(db: Session, user_id: int, email_address: str, name: Optional[str] = None) -> Contact:
    """Find an existing contact by email, or create one."""
    contact = db.execute(
        select(Contact).where(Contact.user_id == user_id).where(Contact.email == email_address)
    ).scalar_one_or_none()
    if contact:
        return contact
    contact = Contact(user_id=user_id, email=email_address, name=name)
    db.add(contact)
    db.commit()
    db.refresh(contact)
    return contact


def auto_extract_from_email(db: Session, user_id: int, email: Email) -> None:
    """Extract sender info and create/update a contact record."""
    sender = email.sender or ""
    # Parse "Name <email@addr.com>" format
    match = _EMAIL_RE.search(sender)
    if not match:
        return
    email_addr = match.group(0).lower()
    name_part = sender.split("<")[0].strip().strip('"')
    contact = get_or_create_contact(db, user_id, email_addr, name_part or None)

    # Update email count / last interaction
    db.commit()


def create_contact(db: Session, user_id: int, data: dict) -> Contact:
    contact = Contact(
        user_id=user_id,
        email=data["email"],
        name=data.get("name"),
        company=data.get("company"),
        phone=data.get("phone"),
        notes=data.get("notes"),
    )
    db.add(contact)
    db.commit()
    db.refresh(contact)
    return contact


def update_contact(db: Session, contact: Contact, data: dict) -> Contact:
    for field in ("email", "name", "company", "phone", "notes"):
        if field in data:
            setattr(contact, field, data[field])
    db.commit()
    db.refresh(contact)
    return contact


def delete_contact(db: Session, contact: Contact) -> None:
    db.delete(contact)
    db.commit()


def get_contact_stats(db: Session, user_id: int, email_addr: str) -> dict:
    """Get interaction stats for a contact email address."""
    total = db.execute(
        select(func.count(Email.id))
        .where(Email.user_id == user_id)
        .where(Email.sender.ilike(f"%{email_addr}%"))
    ).scalar_one()
    responded = db.execute(
        select(func.count(Email.id))
        .where(Email.user_id == user_id)
        .where(Email.sender.ilike(f"%{email_addr}%"))
        .where(Email.status == "responded")
    ).scalar_one()
    return {"total_emails": total, "responded": responded}
