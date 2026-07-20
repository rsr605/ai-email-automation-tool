"""Emails router."""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Email, Reply
from app.schemas import (
    AnalyzeResponse,
    CategoryOut,
    EmailCreate,
    EmailListItem,
    EmailListResponse,
    EmailOut,
    MessageResponse,
)
from app.services import email_service

router = APIRouter(prefix="/api/emails", tags=["emails"])


@router.get("", response_model=EmailListResponse)
def list_emails(
    category: Optional[str] = Query(None),
    urgency: Optional[str] = Query(None),
    email_status: Optional[str] = Query(None, alias="status"),
    q: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    items, total = email_service.list_emails(
        db, category=category, urgency=urgency, status=email_status, q=q, page=page, size=size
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
                received_at=em.received_at,
                responded_at=em.responded_at,
                ai_used=em.ai_used,
                has_replies=bool(em.replies),
            )
        )
    return EmailListResponse(items=list_items, total=total, page=page, size=size)


@router.post("", response_model=EmailOut, status_code=status.HTTP_201_CREATED)
def create_email(payload: EmailCreate, db: Session = Depends(get_db)):
    data = payload.model_dump()
    em = email_service.create_email(db, data)
    return em


@router.get("/{email_id}", response_model=EmailOut)
def get_email(email_id: int, db: Session = Depends(get_db)):
    em = email_service.get_email(db, email_id)
    if not em:
        raise HTTPException(404, "Email not found")
    return em


@router.post("/{email_id}/analyze", response_model=AnalyzeResponse)
def analyze_email(email_id: int, db: Session = Depends(get_db)):
    em = email_service.get_email(db, email_id)
    if not em:
        raise HTTPException(404, "Email not found")
    result = email_service.analyze_email(db, em)
    db.refresh(em)
    return AnalyzeResponse(
        email_id=em.id,
        category=em.category,
        urgency=em.urgency,
        entities=em.entities,
        ai_used=result["ai_used"],
        replies_created=result["replies_created"],
    )
