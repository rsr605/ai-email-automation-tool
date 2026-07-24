"""Replies router."""
from __future__ import annotations

import secrets
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import Email, Reply, SentEmailTracking, User
from app.schemas import ReplyOut, ReplySendRequest, ReplySendResponse, ScheduleReplyRequest, MessageResponse, UndoSendResponse, SentTrackingOut, CoachScoreResponse
from app.services import reply_service

router = APIRouter(prefix="/api/replies", tags=["replies"], dependencies=[Depends(get_current_user)])


@router.get("", response_model=list[ReplyOut])
def list_replies(
    email_id: int | None = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    stmt = select(Reply).join(Email, Reply.email_id == Email.id)
    if email_id is not None:
        stmt = stmt.where(Reply.email_id == email_id)
    stmt = stmt.where(Email.user_id == current_user.id)
    stmt = stmt.order_by(Reply.created_at.desc())
    return list(db.execute(stmt).scalars().all())


@router.post("/{reply_id}/send", response_model=ReplySendResponse)
def send_reply(
    reply_id: int,
    payload: ReplySendRequest = ReplySendRequest(),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    reply = db.get(Reply, reply_id)
    if not reply:
        raise HTTPException(404, "Reply not found")
    # Ownership check
    if reply.email.user_id is not None and reply.email.user_id != current_user.id:
        raise HTTPException(404, "Reply not found")
    delivered, method = reply_service.send_reply(db, reply, edited_body=payload.body)

    # Create read-receipt tracking record
    tracking = SentEmailTracking(
        reply_id=reply.id,
        user_id=current_user.id,
        recipient=reply.email.sender or "",
        subject=reply.email.subject,
        tracking_id=secrets.token_urlsafe(24),
        sent_at=datetime.utcnow(),
        undo_expires_at=datetime.utcnow() + timedelta(seconds=10),
    )
    db.add(tracking)
    db.commit()

    return ReplySendResponse(
        id=reply.id,
        email_id=reply.email_id,
        used=reply.used,
        sent_at=reply.sent_at,
        email_status=reply.email.status,
        delivered=delivered,
        delivery_method=method,
    )


@router.post("/{reply_id}/undo-send", response_model=UndoSendResponse)
def undo_send(
    reply_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Undo a reply send within the 10-second window."""
    tracking = db.execute(
        select(SentEmailTracking)
        .where(SentEmailTracking.reply_id == reply_id)
        .where(SentEmailTracking.user_id == current_user.id)
        .where(SentEmailTracking.is_undone == False)  # noqa: E712
        .order_by(SentEmailTracking.sent_at.desc())
    ).scalars().first()

    if not tracking:
        raise HTTPException(404, "No undoable send found")
    if tracking.undo_expires_at and datetime.utcnow() > tracking.undo_expires_at:
        raise HTTPException(400, "Undo window has expired")

    # Mark as undone
    tracking.is_undone = True

    # Revert the reply: un-mark as used
    reply = db.get(Reply, reply_id)
    if reply:
        reply.used = False
        reply.sent_at = None
        reply.delivered = False

    # Revert email status if it was set to responded
    if reply and reply.email:
        if reply.email.status == "responded":
            reply.email.status = "analyzed"
        reply.email.responded_at = None

    db.commit()
    return UndoSendResponse(
        reply_id=reply_id,
        undone=True,
        message="Send undone — reply is back to draft",
    )


@router.get("/tracking", response_model=list[SentTrackingOut])
def list_tracking(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List sent email tracking records with read status."""
    return list(db.execute(
        select(SentEmailTracking)
        .where(SentEmailTracking.user_id == current_user.id)
        .where(SentEmailTracking.is_undone == False)  # noqa: E712
        .order_by(SentEmailTracking.sent_at.desc())
        .limit(50)
    ).scalars().all())


@router.get("/{reply_id}/tracking", response_model=SentTrackingOut)
def get_reply_tracking(
    reply_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get read receipt tracking status for a specific reply."""
    tracking = db.execute(
        select(SentEmailTracking)
        .where(SentEmailTracking.reply_id == reply_id)
        .where(SentEmailTracking.user_id == current_user.id)
        .where(SentEmailTracking.is_undone == False)  # noqa: E712
        .order_by(SentEmailTracking.sent_at.desc())
    ).scalars().first()
    if not tracking:
        raise HTTPException(404, "No tracking record found for this reply")
    return tracking


@router.post("/{reply_id}/schedule", response_model=MessageResponse)
def schedule_reply(
    reply_id: int,
    payload: ScheduleReplyRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    reply = db.get(Reply, reply_id)
    if not reply:
        raise HTTPException(404, "Reply not found")
    if reply.email.user_id is not None and reply.email.user_id != current_user.id:
        raise HTTPException(404, "Reply not found")
    reply_service.schedule_reply(db, reply, payload.scheduled_at, payload.body)
    return MessageResponse(message=f"Reply scheduled for {payload.scheduled_at.isoformat()}")


# ============================================================================
# WORLD-CLASS FEATURE: EMAIL COACH
# ============================================================================

@router.post("/{reply_id}/coach", response_model=CoachScoreResponse)
def score_reply_draft(
    reply_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Score a reply draft on tone, clarity, length, and persuasiveness."""
    from app.ai.email_coach import score_reply
    reply = db.get(Reply, reply_id)
    if not reply:
        raise HTTPException(404, "Reply not found")
    if reply.email.user_id is not None and reply.email.user_id != current_user.id:
        raise HTTPException(404, "Reply not found")

    result = score_reply(
        reply.body,
        original_subject=reply.email.subject or "",
        original_body=reply.email.body[:500],
        recipient=reply.email.sender or "",
        tone=reply.tone,
    )
    if not result:
        raise HTTPException(500, "Could not score reply")

    reply.coach_score = result
    db.commit()

    return CoachScoreResponse(**result)
