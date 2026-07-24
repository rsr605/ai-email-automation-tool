"""Webhooks router."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import User, Webhook
from app.schemas import WebhookCreate, WebhookOut, WebhookUpdate

router = APIRouter(prefix="/api/webhooks", tags=["webhooks"], dependencies=[Depends(get_current_user)])


@router.get("", response_model=list[WebhookOut])
def list_webhooks(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return list(db.query(Webhook).filter(Webhook.user_id == current_user.id).order_by(Webhook.created_at.desc()))


@router.post("", response_model=WebhookOut, status_code=status.HTTP_201_CREATED)
def create_webhook(payload: WebhookCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    webhook = Webhook(
        user_id=current_user.id,
        url=payload.url,
        events=payload.events,
        is_active=payload.is_active,
        secret=payload.secret,
    )
    db.add(webhook)
    db.commit()
    db.refresh(webhook)
    return webhook


@router.patch("/{webhook_id}", response_model=WebhookOut)
def update_webhook(webhook_id: int, payload: WebhookUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    webhook = db.get(Webhook, webhook_id)
    if not webhook or webhook.user_id != current_user.id:
        raise HTTPException(404, "Webhook not found")
    for field in ("url", "events", "is_active", "secret"):
        if field in payload.model_dump(exclude_unset=True):
            setattr(webhook, field, payload.model_dump(exclude_unset=True)[field])
    db.commit()
    db.refresh(webhook)
    return webhook


@router.delete("/{webhook_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_webhook(webhook_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    webhook = db.get(Webhook, webhook_id)
    if not webhook or webhook.user_id != current_user.id:
        raise HTTPException(404, "Webhook not found")
    db.delete(webhook)
    db.commit()
