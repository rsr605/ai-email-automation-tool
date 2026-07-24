"""Automation rule engine: evaluate conditions and execute actions on emails."""
from __future__ import annotations

import logging
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import AutomationRule, Category, Email, FollowUp
from app.config import settings
from datetime import datetime, timedelta

logger = logging.getLogger("app.services.automation")


def list_rules(db: Session, user_id: int) -> list[AutomationRule]:
    return list(
        db.execute(
            select(AutomationRule)
            .where(AutomationRule.user_id == user_id)
            .order_by(AutomationRule.priority.desc(), AutomationRule.created_at.asc())
        ).scalars().all()
    )


def get_rule(db: Session, rule_id: int) -> AutomationRule | None:
    return db.get(AutomationRule, rule_id)


def create_rule(db: Session, user_id: int, data: dict) -> AutomationRule:
    rule = AutomationRule(
        user_id=user_id,
        name=data["name"],
        conditions=data["conditions"],
        actions=data["actions"],
        is_active=data.get("is_active", True),
        priority=data.get("priority", 0),
    )
    db.add(rule)
    db.commit()
    db.refresh(rule)
    return rule


def update_rule(db: Session, rule: AutomationRule, data: dict) -> AutomationRule:
    for field in ("name", "conditions", "actions", "is_active", "priority"):
        if field in data:
            setattr(rule, field, data[field])
    db.commit()
    db.refresh(rule)
    return rule


def delete_rule(db: Session, rule: AutomationRule) -> None:
    db.delete(rule)
    db.commit()


# ---- Condition evaluation ----

def _match_condition(email: Email, field: str, operator: str, value: Any) -> bool:
    """Evaluate a single condition against an email."""
    email_val = getattr(email, field, None)
    if email_val is None:
        # Check sender, subject, body text matching
        if field in ("subject", "body", "sender"):
            email_val = getattr(email, field, "") or ""
        else:
            return False

    if operator == "equals":
        return str(email_val).lower() == str(value).lower()
    elif operator == "contains":
        return str(value).lower() in str(email_val).lower()
    elif operator == "starts_with":
        return str(email_val).lower().startswith(str(value).lower())
    elif operator == "in":
        # value is a list
        return str(email_val).lower() in [str(v).lower() for v in value]
    elif operator == "not_equals":
        return str(email_val).lower() != str(value).lower()
    return False


def _evaluate_conditions(email: Email, conditions: dict) -> bool:
    """Evaluate all conditions. Supports AND/OR logic."""
    logic = conditions.get("logic", "and")
    rules = conditions.get("rules", [])
    if not rules:
        return False

    results = []
    for rule in rules:
        field = rule.get("field", "")
        operator = rule.get("operator", "equals")
        value = rule.get("value", "")
        results.append(_match_condition(email, field, operator, value))

    if logic == "or":
        return any(results)
    return all(results)


# ---- Action execution ----

def _execute_action(db: Session, email: Email, action: dict) -> None:
    """Execute a single action on an email."""
    action_type = action.get("type", "")

    if action_type == "set_category":
        cat_name = action.get("value", "other")
        cat = db.execute(
            select(Category).where(Category.name == cat_name)
        ).scalar_one_or_none()
        if cat:
            email.category_id = cat.id

    elif action_type == "set_urgency":
        email.urgency = action.get("value", "normal")

    elif action_type == "set_status":
        email.status = action.get("value", "pending")

    elif action_type == "assign_to":
        email.assigned_to = action.get("value")

    elif action_type == "schedule_followup":
        delay_hours = int(action.get("value", 48))
        # Cancel existing pending follow-ups
        existing = list(db.execute(
            select(FollowUp).where(FollowUp.email_id == email.id).where(FollowUp.status == "pending")
        ).scalars().all())
        for fu in existing:
            fu.status = "cancelled"
        db.add(FollowUp(
            email_id=email.id,
            due_at=datetime.utcnow() + timedelta(hours=delay_hours),
            status="pending",
            notes=f"Auto-scheduled by automation rule (delay={delay_hours}h)",
        ))

    elif action_type == "archive":
        email.is_archived = True


def apply_rules_to_email(db: Session, email: Email, user_id: int | None = None) -> int:
    """
    Evaluate all active automation rules for the email's user.
    Returns the number of rules that matched + executed.
    """
    uid = user_id or email.user_id
    if uid is None:
        return 0

    rules = list(db.execute(
        select(AutomationRule)
        .where(AutomationRule.user_id == uid)
        .where(AutomationRule.is_active == True)  # noqa: E712
        .order_by(AutomationRule.priority.desc())
    ).scalars().all())

    matched = 0
    for rule in rules:
        if _evaluate_conditions(email, rule.conditions):
            for action in rule.actions.get("actions", []):
                _execute_action(db, email, action)
            matched += 1
            logger.info("Automation rule '%s' matched email %s", rule.name, email.id)

    if matched:
        db.commit()
    return matched
