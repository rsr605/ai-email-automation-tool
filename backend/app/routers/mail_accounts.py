"""Mail accounts router."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import User
from app.schemas import MailAccountCreate, MailAccountOut, MailAccountUpdate
from app.services import mail_account_service

router = APIRouter(prefix="/api/mail-accounts", tags=["mail-accounts"], dependencies=[Depends(get_current_user)])


@router.get("", response_model=list[MailAccountOut])
def list_accounts(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return mail_account_service.list_accounts(db, current_user.id)


@router.post("", response_model=MailAccountOut, status_code=status.HTTP_201_CREATED)
def create_account(payload: MailAccountCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return mail_account_service.create_account(db, current_user.id, payload.model_dump())


@router.get("/{account_id}", response_model=MailAccountOut)
def get_account(account_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    account = mail_account_service.get_account(db, account_id)
    if not account or account.user_id != current_user.id:
        raise HTTPException(404, "Account not found")
    return account


@router.patch("/{account_id}", response_model=MailAccountOut)
def update_account(account_id: int, payload: MailAccountUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    account = mail_account_service.get_account(db, account_id)
    if not account or account.user_id != current_user.id:
        raise HTTPException(404, "Account not found")
    return mail_account_service.update_account(db, account, payload.model_dump(exclude_unset=True))


@router.delete("/{account_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_account(account_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    account = mail_account_service.get_account(db, account_id)
    if not account or account.user_id != current_user.id:
        raise HTTPException(404, "Account not found")
    mail_account_service.delete_account(db, account)
