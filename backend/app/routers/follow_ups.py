"""Follow-ups router."""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import FollowUp, User
from app.schemas import FollowUpOut, FollowUpUpdate, MessageResponse
from app.services import followup_service

router = APIRouter(prefix="/api/follow-ups", tags=["follow-ups"], dependencies=[Depends(get_current_user)])


@router.get("", response_model=list[FollowUpOut])
def list_followups(
    status_filter: Optional[str] = Query(None, alias="status"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return followup_service.list_followups(db, status=status_filter, user_id=current_user.id)


@router.patch("/{followup_id}", response_model=FollowUpOut)
def update_followup(
    followup_id: int,
    payload: FollowUpUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    fu = db.get(FollowUp, followup_id)
    if not fu:
        raise HTTPException(404, "Follow-up not found")
    if fu.email.user_id is not None and fu.email.user_id != current_user.id:
        raise HTTPException(404, "Follow-up not found")
    try:
        return followup_service.update_status(db, fu, payload.status, payload.notes)
    except ValueError as exc:
        raise HTTPException(400, str(exc))


@router.post("/process-overdue", response_model=MessageResponse)
def process_overdue(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    count = followup_service.process_overdue(db, user_id=current_user.id)
    return MessageResponse(message=f"Processed {count} overdue follow-ups", detail={"count": count})
