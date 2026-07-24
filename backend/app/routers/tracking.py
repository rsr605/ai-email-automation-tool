"""Tracking pixel router for read receipts (public, no auth)."""
from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import SentEmailTracking

router = APIRouter(prefix="/api/t", tags=["tracking"])

# 1x1 transparent GIF
_TRACKING_PIXEL = bytes([
    0x47, 0x49, 0x46, 0x38, 0x39, 0x61, 0x01, 0x00, 0x01, 0x00,
    0x80, 0x00, 0x00, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0x21,
    0xF9, 0x04, 0x01, 0x00, 0x00, 0x00, 0x00, 0x2C, 0x00, 0x00,
    0x00, 0x00, 0x01, 0x00, 0x01, 0x00, 0x00, 0x02, 0x01, 0x44,
    0x00, 0x3B,
])


@router.get("/{tracking_id}.gif")
def track_open(tracking_id: str, db: Session = Depends(get_db)):
    """Tracking pixel endpoint. Returns a 1x1 GIF and records the open."""
    tracking = db.execute(
        select(SentEmailTracking).where(SentEmailTracking.tracking_id == tracking_id)
    ).scalars().first()

    if tracking and not tracking.is_undone:
        if tracking.opened_at is None:
            tracking.opened_at = datetime.utcnow()
        tracking.open_count += 1
        db.commit()

    return Response(content=_TRACKING_PIXEL, media_type="image/gif")
