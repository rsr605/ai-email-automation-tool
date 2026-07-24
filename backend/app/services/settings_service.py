"""User settings service: get/update user preferences."""
from __future__ import annotations

import logging
from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings as app_settings
from app.models import User, UserSettings

logger = logging.getLogger("app.services.settings")


def get_user_settings(db: Session, user: User) -> UserSettings:
    """Get or create user settings."""
    us = db.execute(
        select(UserSettings).where(UserSettings.user_id == user.id)
    ).scalar_one_or_none()
    if us is None:
        us = UserSettings(user_id=user.id)
        db.add(us)
        db.commit()
        db.refresh(us)
    return us


def update_user_settings(
    db: Session, user: User, default_tone: Optional[str] = None, auto_analyze: Optional[bool] = None,
    theme: Optional[str] = None,
) -> UserSettings:
    us = get_user_settings(db, user)
    if default_tone is not None:
        us.default_tone = default_tone
    if auto_analyze is not None:
        us.auto_analyze = auto_analyze
    if theme is not None:
        us.theme = theme
    db.commit()
    db.refresh(us)
    return us


def get_connections_status() -> dict:
    """Return read-only connection statuses from env config."""
    return {
        "imap": {
            "enabled": app_settings.imap_enabled,
            "host": app_settings.imap_host or None,
            "user": app_settings.imap_user or None,
            "port": app_settings.imap_port,
            "ssl": app_settings.imap_ssl,
        },
        "smtp": {
            "enabled": app_settings.smtp_enabled,
            "host": app_settings.smtp_host or None,
            "user": app_settings.smtp_user or None,
            "port": app_settings.smtp_port,
            "use_tls": app_settings.smtp_use_tls,
        },
        "ai": {
            "enabled": app_settings.llm_enabled,
            "model": app_settings.llm_model,
        },
    }
