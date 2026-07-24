"""Email sequence service: create, enroll, dispatch steps."""
from __future__ import annotations

import logging
from datetime import datetime, timedelta
from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import EmailSequence, SequenceStep, SequenceEnrollment

logger = logging.getLogger("app.services.sequence")


def list_sequences(db: Session, *, user_id: int) -> list[EmailSequence]:
    return list(db.execute(
        select(EmailSequence)
        .where(EmailSequence.user_id == user_id)
        .order_by(EmailSequence.created_at.desc())
    ).scalars().unique().all())


def get_sequence(db: Session, seq_id: int, user_id: int) -> Optional[EmailSequence]:
    return db.execute(
        select(EmailSequence)
        .where(EmailSequence.id == seq_id, EmailSequence.user_id == user_id)
    ).scalars().unique().first()


def create_sequence(db: Session, *, user_id: int, data: dict) -> EmailSequence:
    seq = EmailSequence(
        user_id=user_id,
        name=data["name"],
        description=data.get("description"),
        trigger=data.get("trigger", "manual"),
        trigger_config=data.get("trigger_config"),
        stop_on_reply=data.get("stop_on_reply", True),
        is_active=data.get("is_active", True),
    )
    db.add(seq)
    db.flush()

    for step_data in data.get("steps", []):
        step = SequenceStep(
            sequence_id=seq.id,
            step_order=step_data.get("step_order", 0),
            subject=step_data.get("subject"),
            body=step_data["body"],
            delay_hours=step_data.get("delay_hours", 24),
            tone=step_data.get("tone", "professional"),
        )
        db.add(step)

    db.commit()
    db.refresh(seq)
    return seq


def update_sequence(db: Session, seq_id: int, user_id: int, data: dict) -> Optional[EmailSequence]:
    seq = get_sequence(db, seq_id, user_id)
    if not seq:
        return None
    for field in ("name", "description", "trigger", "trigger_config", "stop_on_reply", "is_active"):
        if field in data and data[field] is not None:
            setattr(seq, field, data[field])
    # Replace steps if provided
    if "steps" in data:
        for old_step in list(seq.steps):
            db.delete(old_step)
        db.flush()
        for step_data in data["steps"]:
            step = SequenceStep(
                sequence_id=seq.id,
                step_order=step_data.get("step_order", 0),
                subject=step_data.get("subject"),
                body=step_data["body"],
                delay_hours=step_data.get("delay_hours", 24),
                tone=step_data.get("tone", "professional"),
            )
            db.add(step)
    db.commit()
    db.refresh(seq)
    return seq


def delete_sequence(db: Session, seq_id: int, user_id: int) -> bool:
    seq = get_sequence(db, seq_id, user_id)
    if not seq:
        return False
    db.delete(seq)
    db.commit()
    return True


def enroll_contact(
    db: Session, seq_id: int, user_id: int, contact_email: str, contact_name: Optional[str] = None
) -> Optional[SequenceEnrollment]:
    seq = get_sequence(db, seq_id, user_id)
    if not seq or not seq.steps:
        return None
    first_step = sorted(seq.steps, key=lambda s: s.step_order)[0]
    enrollment = SequenceEnrollment(
        sequence_id=seq_id,
        contact_email=contact_email,
        contact_name=contact_name,
        current_step=0,
        status="active",
        next_step_at=datetime.utcnow() + timedelta(hours=first_step.delay_hours),
    )
    db.add(enrollment)
    db.commit()
    db.refresh(enrollment)
    return enrollment


def list_enrollments(db: Session, seq_id: int, user_id: int) -> list[SequenceEnrollment]:
    seq = get_sequence(db, seq_id, user_id)
    if not seq:
        return []
    return list(db.execute(
        select(SequenceEnrollment)
        .where(SequenceEnrollment.sequence_id == seq_id)
        .order_by(SequenceEnrollment.enrolled_at.desc())
    ).scalars().all())


def get_due_enrollments(db: Session) -> list[tuple[SequenceEnrollment, EmailSequence, SequenceStep]]:
    """Get all enrollments due for their next step. Used by scheduler."""
    now = datetime.utcnow()
    enrollments = db.execute(
        select(SequenceEnrollment)
        .where(SequenceEnrollment.status == "active")
        .where(SequenceEnrollment.next_step_at <= now)
    ).scalars().all()

    results = []
    for enr in enrollments:
        seq = db.execute(
            select(EmailSequence).where(EmailSequence.id == enr.sequence_id)
        ).scalars().unique().first()
        if not seq or not seq.is_active:
            continue
        steps = sorted(seq.steps, key=lambda s: s.step_order)
        if enr.current_step >= len(steps):
            # Completed all steps
            enr.status = "completed"
            enr.completed_at = now
            continue
        step = steps[enr.current_step]
        results.append((enr, seq, step))

    db.commit()
    return results


def advance_enrollment(db: Session, enrollment: SequenceEnrollment, sequence: EmailSequence) -> None:
    """Advance enrollment to next step after a step is dispatched."""
    steps = sorted(sequence.steps, key=lambda s: s.step_order)
    enrollment.current_step += 1
    if enrollment.current_step >= len(steps):
        enrollment.status = "completed"
        enrollment.completed_at = datetime.utcnow()
        enrollment.next_step_at = None
    else:
        next_step = steps[enrollment.current_step]
        enrollment.next_step_at = datetime.utcnow() + timedelta(hours=next_step.delay_hours)
    db.commit()
