"""Settings router: user preferences + connection status."""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import User
from app.schemas import ConnectionStatus, UserSettingsOut, UserSettingsUpdate
from app.services import settings_service

router = APIRouter(prefix="/api/settings", tags=["settings"])


@router.get("", response_model=UserSettingsOut)
def get_settings(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    us = settings_service.get_user_settings(db, current_user)
    return us


@router.patch("", response_model=UserSettingsOut)
def update_settings(
    payload: UserSettingsUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    us = settings_service.update_user_settings(
        db, current_user,
        default_tone=payload.default_tone,
        auto_analyze=payload.auto_analyze,
        theme=payload.theme,
    )
    return us


@router.get("/connections", response_model=ConnectionStatus)
def get_connections(current_user: User = Depends(get_current_user)):
    return settings_service.get_connections_status()
