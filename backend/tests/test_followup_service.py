"""Template service: CRUD for reusable email templates."""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Template


def list_templates(db: Session, user_id: int) -> list[Template]:
    return list(
        db.execute(
            select(Template)
            .where(Template.user_id == user_id)
            .order_by(Template.updated_at.desc())
        ).scalars().all()
    )


def get_template(db: Session, template_id: int) -> Template | None:
    return db.get(Template, template_id)


def create_template(db: Session, user_id: int, data: dict) -> Template:
    tpl = Template(
        user_id=user_id,
        name=data["name"],
        subject=data.get("subject"),
        body=data["body"],
        category_id=data.get("category_id"),
        tone=data.get("tone", "professional"),
    )
    db.add(tpl)
    db.commit()
    db.refresh(tpl)
    return tpl


def update_template(db: Session, tpl: Template, data: dict) -> Template:
    for field in ("name", "subject", "body", "category_id", "tone"):
        if field in data:
            setattr(tpl, field, data[field])
    db.commit()
    db.refresh(tpl)
    return tpl


def delete_template(db: Session, tpl: Template) -> None:
    db.delete(tpl)
    db.commit()
