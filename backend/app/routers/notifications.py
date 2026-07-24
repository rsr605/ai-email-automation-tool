"""Notifications router."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import User
from app.schemas import NotificationCountResponse, NotificationOut
from app.services import notification_service

router = APIRouter(prefix="/api/notifications", tags=["notifications"], dependencies=[Depends(get_current_user)])


@router.get("", response_model=list[NotificationOut])
def list_notifications(
    unread_only: bool = Query(False),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return notification_service.list_notifications(db, current_user.id, unread_only=unread_only)


@router.get("/count", response_model=NotificationCountResponse)
def get_unread_count(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    from sqlalchemy import func, select
    from app.models import Notification
    unread = notification_service.get_unread_count(db, current_user.id)
    total = db.execute(
        select(func.count(Notification.id)).where(Notification.user_id == current_user.id)
    ).scalar_one()
    return NotificationCountResponse(unread=unread, total=total)


@router.post("/{notification_id}/read", response_model=NotificationOut)
def mark_read(notification_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    from app.models import Notification
    notif = db.get(Notification, notification_id)
    if not notif or notif.user_id != current_user.id:
        raise HTTPException(404, "Notification not found")
    notif.is_read = True
    db.commit()
    db.refresh(notif)
    return notif


@router.post("/read-all", response_model=NotificationCountResponse)
def mark_all_read(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    count = notification_service.mark_all_read(db, current_user.id)
    return NotificationCountResponse(unread=0, total=count)
