"""Analytics router."""
from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import User
from app.schemas import AnalyticsResponse, VelocityResponse
from app.services import analytics_service, velocity_service

router = APIRouter(prefix="/api/analytics", tags=["analytics"], dependencies=[Depends(get_current_user)])


@router.get("", response_model=AnalyticsResponse)
def get_analytics(
    days: int = Query(30, ge=1, le=365),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return analytics_service.compute_analytics(db, days=days, user_id=current_user.id)


@router.get("/velocity", response_model=VelocityResponse)
def get_velocity(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get velocity metrics: emails processed, response time, streaks, time saved."""
    return velocity_service.get_velocity_metrics(db, user_id=current_user.id)
