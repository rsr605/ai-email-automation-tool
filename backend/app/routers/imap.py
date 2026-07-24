"""IMAP router: status + manual fetch trigger."""
from __future__ import annotations

from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import Email, User
from app.config import settings
from app.schemas import ImapFetchResponse, ImapStatusResponse
from app.services import email_service, imap_client

router = APIRouter(prefix="/api/imap", tags=["imap"], dependencies=[Depends(get_current_user)])


@router.get("/status", response_model=ImapStatusResponse)
def imap_status(current_user: User = Depends(get_current_user)):
    return ImapStatusResponse(
        enabled=imap_client.imap_enabled(),
        host=settings.imap_host or None,
        user=settings.imap_user or None,
    )


@router.post("/fetch", response_model=ImapFetchResponse)
def imap_fetch(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not imap_client.imap_enabled():
        raise HTTPException(400, "IMAP is not configured. Set IMAP_HOST, IMAP_USER, IMAP_PASSWORD in env.")
    try:
        fetched_emails, deduped = imap_client.fetch_new_emails(since_hours=24)
    except Exception as exc:
        raise HTTPException(502, f"IMAP fetch failed: {exc}")
    inserted = 0
    for em in fetched_emails:
        mid = em.get("message_id")
        if mid:
            exists = db.execute(select(Email).where(Email.message_id == mid)).scalar_one_or_none()
            if exists:
                continue
        data = {
            "message_id": mid,
            "sender": em["sender"],
            "recipient": em.get("recipient"),
            "subject": em.get("subject"),
            "body": em["body"],
            "received_at": em.get("received_at") or datetime.utcnow(),
            "user_id": current_user.id,
        }
        email_service.create_email(db, data)
        inserted += 1
    return ImapFetchResponse(
        fetched=inserted,
        deduped=deduped,
        message=f"Fetched {inserted} new email(s); {deduped} duplicate(s) skipped",
    )
