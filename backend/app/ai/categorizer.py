"""Email categorization: AI-first with rule-based fallback."""
from __future__ import annotations

import logging
import re
from typing import Optional

from app.ai.client import chat_json, llm_available

logger = logging.getLogger("app.ai.categorizer")

# Canonical category names (must match seeded categories).
VALID_CATEGORIES = ("work", "personal", "billing", "support", "marketing", "social", "security", "other")
VALID_URGENCIES = ("low", "normal", "high", "urgent")


def categorize(subject: str, body: str) -> tuple[str, str, dict, bool]:
    """
    Categorize an email.

    Returns (category_name, urgency, entities, ai_used).
    Always returns a valid result — never raises.
    """
    if llm_available():
        try:
            result = _categorize_with_ai(subject, body)
            if result is not None:
                cat, urg, ents = result
                return cat, urg, ents, True
        except Exception as exc:  # pragma: no cover - defensive
            logger.warning("AI categorization failed, falling back to rules: %s", exc)

    cat, urg, ents = _categorize_with_rules(subject, body)
    return cat, urg, ents, False


def _categorize_with_ai(subject: str, body: str) -> Optional[tuple[str, str, dict]]:
    prompt_user = (
        f"Subject: {subject or '(no subject)'}\n\n"
        f"Body:\n{body[:2500]}\n\n"
        "Classify this email."
    )
    messages = [
        {
            "role": "system",
            "content": (
                "You are an email classification engine. Classify the email and extract entities.\n"
                f"category must be one of: {', '.join(VALID_CATEGORIES)}.\n"
                f"urgency must be one of: {', '.join(VALID_URGENCIES)}.\n"
                "Respond as JSON with keys: category, urgency, summary (one short sentence), "
                "entities (object with arrays: dates, amounts, contacts). Use ISO date format."
            ),
        },
        {"role": "user", "content": prompt_user},
    ]
    data = chat_json(messages, temperature=0.1, max_tokens=500)
    if not data:
        return None

    category = str(data.get("category", "other")).strip().lower()
    urgency = str(data.get("urgency", "normal")).strip().lower()
    if category not in VALID_CATEGORIES:
        category = "other"
    if urgency not in VALID_URGENCIES:
        urgency = "normal"

    raw_entities = data.get("entities", {}) or {}
    entities = {
        "dates": [str(d) for d in raw_entities.get("dates", [])][:10],
        "amounts": [str(a) for a in raw_entities.get("amounts", [])][:10],
        "contacts": [str(c) for c in raw_entities.get("contacts", [])][:10],
        "summary": str(data.get("summary", ""))[:300],
    }
    return category, urgency, entities


# ---- Rule-based fallback ----
RULES = [
    # (category, list_of_keywords)
    ("billing", ["invoice", "payment", "receipt", "subscription", "bill", "charged", "refund", "order #"]),
    ("support", ["help", "issue", "problem", "error", "bug", "broken", "cannot", "can't", "ticket"]),
    ("security", ["password", "verify", "verification", "security", "login", "account suspended", "2fa", "reset"]),
    ("marketing", ["offer", "deal", "discount", "newsletter", "unsubscribe", "sale", "% off", "promotion"]),
    ("social", ["facebook", "twitter", "linkedin", "instagram", "invitation to connect", "you're invited"]),
    ("work", ["meeting", "project", "deadline", "report", "agenda", "team", "review", "approval", "contract"]),
    ("personal", ["dinner", "lunch", "weekend", "family", "birthday", "congratulations", "vacation"]),
]

URGENCY_KEYWORDS = {
    "urgent": ["urgent", "asap", "immediately", "critical", "emergency", "right away", "action required"],
    "high": ["important", "today", "by end of day", "priority", "please respond", "deadline"],
}

_AMOUNT_RE = re.compile(r"(?:USD|EUR|GBP|\$|€|£)\s?\d+(?:[,.]\d+)?|\d+(?:[,.]\d+)?\s?(?:USD|EUR|GBP)", re.I)
_DATE_RE = re.compile(
    r"\b(?:\d{4}-\d{2}-\d{2}|\d{1,2}/\d{1,2}/\d{2,4}|\d{1,2}\s(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s?\d{0,4})\b",
    re.I,
)
_EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
_PHONE_RE = re.compile(r"\+?\d[\d\s\-()]{7,}\d")


def _categorize_with_rules(subject: str, body: str) -> tuple[str, str, dict]:
    text = f"{subject or ''} {body or ''}".lower()

    category = "other"
    for cat, keywords in RULES:
        if any(kw in text for kw in keywords):
            category = cat
            break

    urgency = "normal"
    for urg_level, keywords in URGENCY_KEYWORDS.items():
        if any(kw in text for kw in keywords):
            urgency = urg_level
            break

    entities = {
        "dates": list(set(_DATE_RE.findall(text)))[:10],
        "amounts": list(set(_AMOUNT_RE.findall(text)))[:10],
        "contacts": list(set(_EMAIL_RE.findall(body or "") + _PHONE_RE.findall(body or "")))[:10],
        "summary": (subject or body[:120])[:300],
    }
    return category, urgency, entities
