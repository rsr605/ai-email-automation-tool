"""Automation rules router."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import User
from app.schemas import AutomationRuleCreate, AutomationRuleOut, AutomationRuleUpdate
from app.services import automation_service

router = APIRouter(prefix="/api/automation", tags=["automation"], dependencies=[Depends(get_current_user)])


@router.get("", response_model=list[AutomationRuleOut])
def list_rules(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return automation_service.list_rules(db, current_user.id)


@router.post("", response_model=AutomationRuleOut, status_code=status.HTTP_201_CREATED)
def create_rule(payload: AutomationRuleCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return automation_service.create_rule(db, current_user.id, payload.model_dump())


@router.get("/{rule_id}", response_model=AutomationRuleOut)
def get_rule(rule_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rule = automation_service.get_rule(db, rule_id)
    if not rule or rule.user_id != current_user.id:
        raise HTTPException(404, "Rule not found")
    return rule


@router.patch("/{rule_id}", response_model=AutomationRuleOut)
def update_rule(rule_id: int, payload: AutomationRuleUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rule = automation_service.get_rule(db, rule_id)
    if not rule or rule.user_id != current_user.id:
        raise HTTPException(404, "Rule not found")
    return automation_service.update_rule(db, rule, payload.model_dump(exclude_unset=True))


@router.delete("/{rule_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_rule(rule_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rule = automation_service.get_rule(db, rule_id)
    if not rule or rule.user_id != current_user.id:
        raise HTTPException(404, "Rule not found")
    automation_service.delete_rule(db, rule)
