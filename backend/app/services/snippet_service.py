"""Snippet service: CRUD + variable substitution."""
from __future__ import annotations

import re
from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Snippet


def list_snippets(db: Session, *, user_id: int, category: Optional[str] = None) -> list[Snippet]:
    stmt = select(Snippet).where(Snippet.user_id == user_id).order_by(Snippet.times_used.desc(), Snippet.created_at.desc())
    if category:
        stmt = stmt.where(Snippet.category == category)
    return list(db.execute(stmt).scalars().all())


def get_snippet(db: Session, snippet_id: int, user_id: int) -> Optional[Snippet]:
    return db.execute(
        select(Snippet).where(Snippet.id == snippet_id, Snippet.user_id == user_id)
    ).scalars().first()


def create_snippet(db: Session, *, user_id: int, data: dict) -> Snippet:
    snippet = Snippet(
        user_id=user_id,
        shortcut=data["shortcut"],
        title=data["title"],
        body=data["body"],
        category=data.get("category"),
    )
    db.add(snippet)
    db.commit()
    db.refresh(snippet)
    return snippet


def update_snippet(db: Session, snippet_id: int, user_id: int, data: dict) -> Optional[Snippet]:
    snippet = get_snippet(db, snippet_id, user_id)
    if not snippet:
        return None
    for field in ("shortcut", "title", "body", "category"):
        if field in data and data[field] is not None:
            setattr(snippet, field, data[field])
    db.commit()
    db.refresh(snippet)
    return snippet


def delete_snippet(db: Session, snippet_id: int, user_id: int) -> bool:
    snippet = get_snippet(db, snippet_id, user_id)
    if not snippet:
        return False
    db.delete(snippet)
    db.commit()
    return True


def substitute_variables(body: str, context: dict) -> str:
    """Replace {{variable}} placeholders with values from context."""
    def replacer(match):
        var_name = match.group(1).strip()
        return str(context.get(var_name, match.group(0)))
    return re.sub(r"\{\{(\w+)\}\}", replacer, body)


def use_snippet(db: Session, snippet_id: int, user_id: int, context: Optional[dict] = None) -> Optional[str]:
    """Get snippet body with variables substituted, increment usage counter."""
    snippet = get_snippet(db, snippet_id, user_id)
    if not snippet:
        return None
    snippet.times_used += 1
    db.commit()
    body = snippet.body
    if context:
        body = substitute_variables(body, context)
    return body
