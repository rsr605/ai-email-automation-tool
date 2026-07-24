"""Templates router."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import User
from app.schemas import TemplateCreate, TemplateOut, TemplateUpdate
from app.services import template_service

router = APIRouter(prefix="/api/templates", tags=["templates"], dependencies=[Depends(get_current_user)])


@router.get("", response_model=list[TemplateOut])
def list_templates(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return template_service.list_templates(db, current_user.id)


@router.post("", response_model=TemplateOut, status_code=status.HTTP_201_CREATED)
def create_template(payload: TemplateCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return template_service.create_template(db, current_user.id, payload.model_dump())


@router.get("/{template_id}", response_model=TemplateOut)
def get_template(template_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    tpl = template_service.get_template(db, template_id)
    if not tpl or tpl.user_id != current_user.id:
        raise HTTPException(404, "Template not found")
    return tpl


@router.patch("/{template_id}", response_model=TemplateOut)
def update_template(template_id: int, payload: TemplateUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    tpl = template_service.get_template(db, template_id)
    if not tpl or tpl.user_id != current_user.id:
        raise HTTPException(404, "Template not found")
    return template_service.update_template(db, tpl, payload.model_dump(exclude_unset=True))


@router.delete("/{template_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_template(template_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    tpl = template_service.get_template(db, template_id)
    if not tpl or tpl.user_id != current_user.id:
        raise HTTPException(404, "Template not found")
    template_service.delete_template(db, tpl)
