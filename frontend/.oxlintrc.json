"""AI-powered natural-language email search router."""
from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.ai.search_parser import parse_search_query
from app.database import get_db
from app.schemas import EmailListItem, SearchRequest, SearchResponse
from app.services import email_service

logger = logging.getLogger("app.routers.search")

router = APIRouter(prefix="/api/emails", tags=["search"])

# Curated example queries surfaced to the user.
EXAMPLE_QUERIES = [
    "urgent emails",
    "unanswered support emails",
    "billing emails from last week",
    "security alerts",
    "marketing emails from last month",
    "high priority emails needing a reply",
    "invoices and payments",
    "emails received today",
]


@router.post("/search", response_model=SearchResponse)
def search_emails(payload: SearchRequest, db: Session = Depends(get_db)):
    """Natural-language email search.

    Parses `query` into structured filters via the AI search parser,
    then runs the DB query. Returns the items + the parsed filters
    (for transparency in the UI) + example suggestions.
    """
    query = (payload.query or "").strip()
    if not query:
        # Empty query → return nothing with ai_used=false
        return SearchResponse(
            items=[],
            total=0,
            ai_used=False,
            parsed_filters={},
            query=query,
            suggestions=EXAMPLE_QUERIES,
        )

    try:
        filters = parse_search_query(query)
        items, total, ai_used = email_service.search_emails(db, filters)
    except HTTPException:
        raise
    except Exception as exc:  # pragma: no cover - defensive
        logger.exception("Search failed for query=%r: %s", query, exc)
        raise HTTPException(500, "Search failed")

    list_items = []
    for em in items:
        list_items.append(
            EmailListItem(
                id=em.id,
                sender=em.sender,
                subject=em.subject,
                category=em.category,
                urgency=em.urgency,
                status=em.status,
                received_at=em.received_at,
                responded_at=em.responded_at,
                ai_used=em.ai_used,
                has_replies=bool(em.replies),
            )
        )

    # Show suggestions when results are thin
    suggestions = EXAMPLE_QUERIES if total == 0 else []

    return SearchResponse(
        items=list_items,
        total=total,
        ai_used=ai_used,
        parsed_filters=filters.to_dict(),
        query=query,
        suggestions=suggestions,
    )
