"""Chat router — conversational inbox AI."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import Email, User
from app.schemas import ChatRequest, ChatResponse
from app.ai.inbox_chat import process_chat_query

router = APIRouter(prefix="/api/chat", tags=["chat"], dependencies=[Depends(get_current_user)])


@router.post("", response_model=ChatResponse)
def chat(
    payload: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Process a natural language query about the user's emails."""
    # Gather recent emails as context (latest 50)
    emails = db.execute(
        select(Email)
        .where(Email.user_id == current_user.id)
        .order_by(Email.received_at.desc())
        .limit(50)
    ).scalars().all()

    email_context = [
        {
            "id": em.id,
            "sender": em.sender,
            "subject": em.subject or "",
            "body_preview": em.body[:300] if em.body else "",
            "date": em.received_at.isoformat() if em.received_at else "",
        }
        for em in emails
    ]

    result = process_chat_query(
        payload.query,
        email_context=email_context,
        user_name=current_user.name or "",
    )

    if not result:
        return ChatResponse(
            answer="I'm having trouble processing that right now. Please try again.",
            related_email_ids=[],
        )

    return ChatResponse(
        answer=result.get("answer", ""),
        related_email_ids=result.get("related_email_ids", []),
    )
