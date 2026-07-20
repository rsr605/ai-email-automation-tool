"""Replies router."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Reply
from app.schemas import ReplyOut, ReplySendResponse
from app.services import reply_service

router = APIRouter(prefix="/api/replies", tags=["replies"])


@router.get("", response_model=list[ReplyOut])
def list_replies(
    email_id: int | None = Query(None),
    db: Session = Depends(get_db),
):
    stmt = select(Reply)
    if email_id is not None:
        stmt = stmt.where(Reply.email_id == email_id)
    stmt = stmt.order_by(Reply.created_at.desc())
    return list(db.execute(stmt).scalars().all())


@router.post("/{reply_id}/send", response_model=ReplySendResponse)
def send_reply(reply_id: int, db: Session = Depends(get_db)):
    reply = db.get(Reply, reply_id)
    if not reply:
        raise HTTPException(404, "Reply not found")
    email = reply_service.send_reply(db, reply)
    return ReplySendResponse(
        id=reply.id,
        email_id=reply.email_id,
        used=reply.used,
        sent_at=reply.sent_at,
        email_status=email.status,
    )
