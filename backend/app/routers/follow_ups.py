"""Follow-ups router."""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import FollowUp
from app.schemas import FollowUpOut, FollowUpUpdate, MessageResponse
from app.services import followup_service

router = APIRouter(prefix="/api/follow-ups", tags=["follow-ups"])


@router.get("", response_model=list[FollowUpOut])
def list_followups(
    status_filter: Optional[str] = Query(None, alias="status"),
    db: Session = Depends(get_db),
):
    return followup_service.list_followups(db, status=status_filter)


@router.patch("/{followup_id}", response_model=FollowUpOut)
def update_followup(
    followup_id: int,
    payload: FollowUpUpdate,
    db: Session = Depends(get_db),
):
    fu = db.get(FollowUp, followup_id)
    if not fu:
        raise HTTPException(404, "Follow-up not found")
    try:
        return followup_service.update_status(db, fu, payload.status, payload.notes)
    except ValueError as exc:
        raise HTTPException(400, str(exc))


@router.post("/process-overdue", response_model=MessageResponse)
def process_overdue(db: Session = Depends(get_db)):
    count = followup_service.process_overdue(db)
    return MessageResponse(message=f"Processed {count} overdue follow-ups", detail={"count": count})
