"""Sequences router — CRUD + enrollment."""
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import User
from app.schemas import (
    MessageResponse,
    SequenceCreate,
    SequenceEnrollRequest,
    SequenceEnrollmentOut,
    SequenceOut,
    SequenceUpdate,
)
from app.services import sequence_service

router = APIRouter(prefix="/api/sequences", tags=["sequences"], dependencies=[Depends(get_current_user)])


@router.get("", response_model=list[SequenceOut])
def list_sequences(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return sequence_service.list_sequences(db, user_id=current_user.id)


@router.post("", response_model=SequenceOut, status_code=201)
def create_sequence(
    payload: SequenceCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return sequence_service.create_sequence(db, user_id=current_user.id, data=payload.model_dump())


@router.get("/{seq_id}", response_model=SequenceOut)
def get_sequence(
    seq_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    seq = sequence_service.get_sequence(db, seq_id, current_user.id)
    if not seq:
        raise HTTPException(404, "Sequence not found")
    return seq


@router.put("/{seq_id}", response_model=SequenceOut)
def update_sequence(
    seq_id: int,
    payload: SequenceUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    seq = sequence_service.update_sequence(db, seq_id, current_user.id, payload.model_dump(exclude_unset=True))
    if not seq:
        raise HTTPException(404, "Sequence not found")
    return seq


@router.delete("/{seq_id}", response_model=MessageResponse)
def delete_sequence(
    seq_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not sequence_service.delete_sequence(db, seq_id, current_user.id):
        raise HTTPException(404, "Sequence not found")
    return MessageResponse(message="Sequence deleted")


@router.post("/{seq_id}/enroll", response_model=SequenceEnrollmentOut, status_code=201)
def enroll_contact(
    seq_id: int,
    payload: SequenceEnrollRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    enr = sequence_service.enroll_contact(
        db, seq_id, current_user.id, payload.contact_email, payload.contact_name
    )
    if not enr:
        raise HTTPException(400, "Sequence not found or has no steps")
    return enr


@router.get("/{seq_id}/enrollments", response_model=list[SequenceEnrollmentOut])
def list_enrollments(
    seq_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return sequence_service.list_enrollments(db, seq_id, current_user.id)
