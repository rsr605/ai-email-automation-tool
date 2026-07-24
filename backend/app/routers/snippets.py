"""Snippets router — CRUD + variable substitution."""
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import User
from app.schemas import (
    MessageResponse,
    SnippetCreate,
    SnippetOut,
    SnippetUpdate,
    SnippetUseRequest,
)
from app.services import snippet_service

router = APIRouter(prefix="/api/snippets", tags=["snippets"], dependencies=[Depends(get_current_user)])


@router.get("", response_model=list[SnippetOut])
def list_snippets(
    category: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return snippet_service.list_snippets(db, user_id=current_user.id, category=category)


@router.post("", response_model=SnippetOut, status_code=201)
def create_snippet(
    payload: SnippetCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return snippet_service.create_snippet(db, user_id=current_user.id, data=payload.model_dump())


@router.get("/{snippet_id}", response_model=SnippetOut)
def get_snippet(
    snippet_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    snippet = snippet_service.get_snippet(db, snippet_id, current_user.id)
    if not snippet:
        raise HTTPException(404, "Snippet not found")
    return snippet


@router.put("/{snippet_id}", response_model=SnippetOut)
def update_snippet(
    snippet_id: int,
    payload: SnippetUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    snippet = snippet_service.update_snippet(db, snippet_id, current_user.id, payload.model_dump(exclude_unset=True))
    if not snippet:
        raise HTTPException(404, "Snippet not found")
    return snippet


@router.delete("/{snippet_id}", response_model=MessageResponse)
def delete_snippet(
    snippet_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not snippet_service.delete_snippet(db, snippet_id, current_user.id):
        raise HTTPException(404, "Snippet not found")
    return MessageResponse(message="Snippet deleted")


@router.post("/{snippet_id}/use", response_model=dict)
def use_snippet(
    snippet_id: int,
    payload: SnippetUseRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    body = snippet_service.use_snippet(db, snippet_id, current_user.id, payload.context)
    if body is None:
        raise HTTPException(404, "Snippet not found")
    return {"body": body}
