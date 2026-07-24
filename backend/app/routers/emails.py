"""Emails router."""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import Email, User, EmailNote
from app.schemas import (
    AnalyzeResponse,
    AssignRequest,
    BulkActionRequest,
    BulkActionResponse,
    CategoryOut,
    CommandSearchResponse,
    EmailCreate,
    EmailListItem,
    EmailListResponse,
    EmailNoteCreate,
    EmailNoteOut,
    EmailOut,
    GhostwriteRequest,
    GhostwriteResponse,
    MessageResponse,
    PriorityScoreResponse,
    SnoozeRequest,
    SummarizeResponse,
    VoiceProfileResponse,
)
from app.services import bulk_service, email_service

router = APIRouter(prefix="/api/emails", tags=["emails"], dependencies=[Depends(get_current_user)])


@router.get("", response_model=EmailListResponse)
def list_emails(
    category: Optional[str] = Query(None),
    urgency: Optional[str] = Query(None),
    email_status: Optional[str] = Query(None, alias="status"),
    q: Optional[str] = Query(None),
    thread_id: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    include_archived: bool = Query(False),
    show_snoozed: bool = Query(False),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    items, total = email_service.list_emails(
        db, user_id=current_user.id,
        category=category, urgency=urgency, status=email_status, q=q,
        thread_id=thread_id,
        page=page, size=size,
        include_archived=include_archived, show_snoozed=show_snoozed,
    )
    list_items = []
    for em in items:
        list_items.append(
            EmailListItem(
                id=em.id,
                sender=em.sender,
                subject=em.subject,
                category=em.category,
                urgency=em.urgency,
                status=em.status,
                sentiment=em.sentiment,
                received_at=em.received_at,
                responded_at=em.responded_at,
                ai_used=em.ai_used,
                has_replies=bool(em.replies),
                is_archived=em.is_archived,
                snoozed_until=em.snoozed_until,
                assigned_to=em.assigned_to,
            )
        )
    return EmailListResponse(items=list_items, total=total, page=page, size=size)


@router.post("", response_model=EmailOut, status_code=status.HTTP_201_CREATED)
def create_email(
    payload: EmailCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    data = payload.model_dump()
    data["user_id"] = current_user.id
    em = email_service.create_email(db, data)
    return em


@router.get("/{email_id}", response_model=EmailOut)
def get_email(
    email_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    em = email_service.get_email(db, email_id)
    if not em:
        raise HTTPException(404, "Email not found")
    if em.user_id is not None and em.user_id != current_user.id:
        raise HTTPException(404, "Email not found")
    return em


@router.post("/{email_id}/analyze", response_model=AnalyzeResponse)
def analyze_email(
    email_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    em = email_service.get_email(db, email_id)
    if not em:
        raise HTTPException(404, "Email not found")
    if em.user_id is not None and em.user_id != current_user.id:
        raise HTTPException(404, "Email not found")
    result = email_service.analyze_email(db, em)
    db.refresh(em)
    return AnalyzeResponse(
        email_id=em.id,
        category=em.category,
        urgency=em.urgency,
        sentiment=em.sentiment,
        entities=em.entities,
        ai_used=result["ai_used"],
        replies_created=result["replies_created"],
    )


# ---- Snooze ----
@router.post("/{email_id}/snooze", response_model=MessageResponse)
def snooze_email(
    email_id: int,
    payload: SnoozeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    em = email_service.get_email(db, email_id)
    if not em or (em.user_id is not None and em.user_id != current_user.id):
        raise HTTPException(404, "Email not found")
    from datetime import datetime, timedelta
    em.snoozed_until = datetime.utcnow() + timedelta(hours=payload.hours)
    db.commit()
    return MessageResponse(message=f"Email snoozed for {payload.hours} hour(s)")


@router.post("/{email_id}/unsnooze", response_model=MessageResponse)
def unsnooze_email(
    email_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    em = email_service.get_email(db, email_id)
    if not em or (em.user_id is not None and em.user_id != current_user.id):
        raise HTTPException(404, "Email not found")
    em.snoozed_until = None
    db.commit()
    return MessageResponse(message="Email unsnoozed")


# ---- Archive ----
@router.post("/{email_id}/archive", response_model=MessageResponse)
def archive_email(
    email_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    em = email_service.get_email(db, email_id)
    if not em or (em.user_id is not None and em.user_id != current_user.id):
        raise HTTPException(404, "Email not found")
    em.is_archived = True
    db.commit()
    return MessageResponse(message="Email archived")


@router.post("/{email_id}/unarchive", response_model=MessageResponse)
def unarchive_email(
    email_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    em = email_service.get_email(db, email_id)
    if not em or (em.user_id is not None and em.user_id != current_user.id):
        raise HTTPException(404, "Email not found")
    em.is_archived = False
    db.commit()
    return MessageResponse(message="Email unarchived")


# ---- Assignment ----
@router.post("/{email_id}/assign", response_model=MessageResponse)
def assign_email(
    email_id: int,
    payload: AssignRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    em = email_service.get_email(db, email_id)
    if not em or (em.user_id is not None and em.user_id != current_user.id):
        raise HTTPException(404, "Email not found")
    em.assigned_to = payload.user_id
    db.commit()
    return MessageResponse(message="Assignment updated")


# ---- Notes ----
@router.get("/{email_id}/notes", response_model=list[EmailNoteOut])
def list_notes(
    email_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    em = email_service.get_email(db, email_id)
    if not em or (em.user_id is not None and em.user_id != current_user.id):
        raise HTTPException(404, "Email not found")
    return list(db.query(EmailNote).filter(EmailNote.email_id == email_id).order_by(EmailNote.created_at.desc()))


@router.post("/{email_id}/notes", response_model=EmailNoteOut, status_code=status.HTTP_201_CREATED)
def add_note(
    email_id: int,
    payload: EmailNoteCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    em = email_service.get_email(db, email_id)
    if not em or (em.user_id is not None and em.user_id != current_user.id):
        raise HTTPException(404, "Email not found")
    note = EmailNote(email_id=email_id, user_id=current_user.id, body=payload.body)
    db.add(note)
    db.commit()
    db.refresh(note)
    return note


@router.delete("/{email_id}/notes/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_note(
    email_id: int,
    note_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    note = db.get(EmailNote, note_id)
    if not note or note.email_id != email_id or note.user_id != current_user.id:
        raise HTTPException(404, "Note not found")
    db.delete(note)
    db.commit()


# ---- Bulk Actions ----
@router.post("/bulk", response_model=BulkActionResponse)
def bulk_action(
    payload: BulkActionRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    action = payload.action
    ids = payload.email_ids
    affected = 0

    if action == "archive":
        affected = bulk_service.bulk_archive(db, ids, current_user.id)
    elif action == "unarchive":
        affected = bulk_service.bulk_unarchive(db, ids, current_user.id)
    elif action == "snooze":
        hours = payload.hours or 4
        affected = bulk_service.bulk_snooze(db, ids, hours, current_user.id)
    elif action == "unsnooze":
        affected = bulk_service.bulk_unsnooze(db, ids, current_user.id)
    elif action == "categorize":
        if not payload.value:
            raise HTTPException(400, "value is required for categorize")
        affected = bulk_service.bulk_categorize(db, ids, payload.value, current_user.id)
    elif action == "urgency":
        if not payload.value:
            raise HTTPException(400, "value is required for urgency")
        affected = bulk_service.bulk_set_urgency(db, ids, payload.value, current_user.id)
    elif action == "assign":
        if not payload.value:
            raise HTTPException(400, "value (user_id) is required for assign")
        affected = bulk_service.bulk_assign(db, ids, int(payload.value), current_user.id)
    elif action == "status":
        if not payload.value:
            raise HTTPException(400, "value is required for status")
        affected = bulk_service.bulk_set_status(db, ids, payload.value, current_user.id)
    elif action == "delete":
        affected = bulk_service.bulk_delete(db, ids, current_user.id)
    else:
        raise HTTPException(400, f"Unknown action: {action}")

    return BulkActionResponse(action=action, affected=affected, message=f"{affected} email(s) affected")


# ---- AI Summary ----
@router.post("/{email_id}/summarize", response_model=SummarizeResponse)
def summarize_email(
    email_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    em = email_service.get_email(db, email_id)
    if not em or (em.user_id is not None and em.user_id != current_user.id):
        raise HTTPException(404, "Email not found")
    from app.ai.summarizer import summarize
    summary, ai_used = summarize(em.subject or "", em.body or "")
    em.ai_summary = summary
    db.commit()
    return SummarizeResponse(email_id=em.id, summary=summary, ai_used=ai_used)


# ---- Command Palette Search ----
@router.get("/search/command", response_model=CommandSearchResponse)
def command_search(
    q: str = Query(..., min_length=1),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Unified search for the command palette: emails, templates, contacts."""
    like = f"%{q}%"
    # Emails (top 5)
    email_items, _ = email_service.list_emails(
        db, user_id=current_user.id, q=q, page=1, size=5
    )
    emails = [
        EmailListItem(
            id=em.id, sender=em.sender, subject=em.subject,
            category=em.category, urgency=em.urgency, status=em.status,
            sentiment=em.sentiment, received_at=em.received_at,
            responded_at=em.responded_at, ai_used=em.ai_used,
            has_replies=bool(em.replies),
        )
        for em in email_items
    ]
    # Templates (top 3)
    from app.models import Template
    templates = [
        {"id": t.id, "name": t.name, "type": "template"}
        for t in db.query(Template).filter(Template.user_id == current_user.id)
        .filter(Template.name.ilike(like)).limit(3).all()
    ]
    # Contacts (top 3)
    from app.models import Contact
    contacts = [
        {"id": c.id, "name": c.name or c.email, "email": c.email, "type": "contact"}
        for c in db.query(Contact).filter(Contact.user_id == current_user.id)
        .filter((Contact.email.ilike(like)) | (Contact.name.ilike(like))).limit(3).all()
    ]
    return CommandSearchResponse(emails=emails, templates=templates, contacts=contacts)


# ============================================================================
# WORLD-CLASS FEATURE ENDPOINTS
# ============================================================================

@router.get("/{email_id}/priority", response_model=PriorityScoreResponse)
def get_priority(
    email_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get or compute the priority score for an email."""
    from app.ai.priority_scorer import score_email
    em = db.get(Email, email_id)
    if not em or em.user_id != current_user.id:
        raise HTTPException(404, "Email not found")
    score, reason = score_email(
        sender=em.sender,
        subject=em.subject or "",
        body=em.body,
        urgency=em.urgency,
        sentiment=em.sentiment,
        intent=em.intent,
    )
    em.priority_score = score
    db.commit()
    return PriorityScoreResponse(email_id=email_id, score=score, reason=reason)


@router.post("/{email_id}/ghostwrite", response_model=GhostwriteResponse)
def ghostwrite_reply(
    email_id: int,
    payload: GhostwriteRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Generate a reply in the user's personal writing voice."""
    from app.ai.ghostwriter import generate_voice_matched_reply
    from app.models import UserSettings, Reply as ReplyModel
    em = db.get(Email, email_id)
    if not em or em.user_id != current_user.id:
        raise HTTPException(404, "Email not found")

    settings_row = db.query(UserSettings).filter(UserSettings.user_id == current_user.id).first()
    voice_profile = settings_row.voice_profile if settings_row else None

    reply_body = None
    if voice_profile:
        reply_body = generate_voice_matched_reply(
            email_subject=em.subject or "",
            email_body=em.body[:1500],
            email_sender=em.sender,
            voice_profile=voice_profile,
            tone=payload.tone,
        )

    voice_matched = bool(reply_body)

    if not reply_body:
        # Fallback to standard reply generation
        from app.ai.reply_engine import generate_replies
        replies = generate_replies(subject=em.subject or "", body=em.body[:1500], sender=em.sender, tones=[payload.tone])
        if replies:
            reply_body = replies[0][0] if replies else ""

    if not reply_body:
        raise HTTPException(500, "Could not generate a reply")

    # Save as a draft reply
    reply = ReplyModel(
        email_id=email_id,
        body=reply_body,
        tone=payload.tone,
        ai_used=True,
    )
    db.add(reply)
    db.commit()
    db.refresh(reply)

    return GhostwriteResponse(email_id=email_id, reply_body=reply_body, voice_matched=voice_matched)


@router.post("/{email_id}/regenerate-voice", response_model=VoiceProfileResponse)
def regenerate_voice_profile(
    email_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Analyze user's past replies to build/update voice profile."""
    from app.ai.ghostwriter import analyze_voice
    from app.models import UserSettings, Reply as ReplyModel
    from sqlalchemy import select

    # Get all sent replies by this user
    sent_replies = db.execute(
        select(ReplyModel.body)
        .join(Email, ReplyModel.email_id == Email.id)
        .where(Email.user_id == current_user.id)
        .where(ReplyModel.used == True)  # noqa: E712
        .order_by(ReplyModel.created_at.desc())
        .limit(50)
    ).scalars().all()

    reply_list = list(sent_replies)
    voice = analyze_voice(reply_list)

    settings_row = db.query(UserSettings).filter(UserSettings.user_id == current_user.id).first()
    if not settings_row:
        settings_row = UserSettings(user_id=current_user.id)
        db.add(settings_row)
    from datetime import datetime
    settings_row.voice_profile = voice
    settings_row.voice_profile_updated_at = datetime.utcnow()
    db.commit()

    return VoiceProfileResponse(
        voice_profile=voice,
        updated_at=settings_row.voice_profile_updated_at,
        sample_count=len(reply_list),
    )
