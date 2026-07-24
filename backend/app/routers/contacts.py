"""Contacts router."""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import User
from app.schemas import ContactCreate, ContactOut, ContactUpdate
from app.services import contact_service

router = APIRouter(prefix="/api/contacts", tags=["contacts"], dependencies=[Depends(get_current_user)])


@router.get("", response_model=list[ContactOut])
def list_contacts(q: Optional[str] = Query(None), current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return contact_service.list_contacts(db, current_user.id, q)


@router.post("", response_model=ContactOut, status_code=status.HTTP_201_CREATED)
def create_contact(payload: ContactCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return contact_service.create_contact(db, current_user.id, payload.model_dump())


@router.get("/{contact_id}", response_model=ContactOut)
def get_contact(contact_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    contact = contact_service.get_contact(db, contact_id)
    if not contact or contact.user_id != current_user.id:
        raise HTTPException(404, "Contact not found")
    return contact


@router.patch("/{contact_id}", response_model=ContactOut)
def update_contact(contact_id: int, payload: ContactUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    contact = contact_service.get_contact(db, contact_id)
    if not contact or contact.user_id != current_user.id:
        raise HTTPException(404, "Contact not found")
    return contact_service.update_contact(db, contact, payload.model_dump(exclude_unset=True))


@router.delete("/{contact_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_contact(contact_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    contact = contact_service.get_contact(db, contact_id)
    if not contact or contact.user_id != current_user.id:
        raise HTTPException(404, "Contact not found")
    contact_service.delete_contact(db, contact)
