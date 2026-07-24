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
VALID_SENTIMENTS = ("positive", "neutral", "negative", "angry")


def categorize(subject: str, body: str) -> tuple[str, str, dict, str, bool]:
    """
    Categorize an email.

    Returns (category_name, urgency, entities, sentiment, ai_used).
    Always returns a valid result — never raises.
    """
    if llm_available():
        try:
            result = _categorize_with_ai(subject, body)
            if result is not None:
                cat, urg, ents, sent = result
                return cat, urg, ents, sent, True
        except Exception as exc:  # pragma: no cover - defensive
            logger.warning("AI categorization failed, falling back to rules: %s", exc)

    cat, urg, ents, sent = _categorize_with_rules(subject, body)
    return cat, urg, ents, sent, False


def _categorize_with_ai(subject: str, body: str) -> Optional[tuple[str, str, dict, str]]:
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
                f"sentiment must be one of: {', '.join(VALID_SENTIMENTS)}.\n"
                "Respond as JSON with keys: category, urgency, sentiment, summary (one short sentence), "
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
    sentiment = str(data.get("sentiment", "neutral")).strip().lower()
    if category not in VALID_CATEGORIES:
        category = "other"
    if urgency not in VALID_URGENCIES:
        urgency = "normal"
    if sentiment not in VALID_SENTIMENTS:
        sentiment = "neutral"

    raw_entities = data.get("entities", {}) or {}
    entities = {
        "dates": [str(d) for d in raw_entities.get("dates", [])][:10],
        "amounts": [str(a) for a in raw_entities.get("amounts", [])][:10],
        "contacts": [str(c) for c in raw_entities.get("contacts", [])][:10],
        "summary": str(data.get("summary", ""))[:300],
    }
    return category, urgency, entities, sentiment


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


def _categorize_with_rules(subject: str, body: str) -> tuple[str, str, dict, str]:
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

    # Sentiment detection
    sentiment = "neutral"
    angry_count = sum(1 for kw in ANGRY_KEYWORDS if kw in text)
    neg_count = sum(1 for kw in NEGATIVE_KEYWORDS if kw in text)
    pos_count = sum(1 for kw in POSITIVE_KEYWORDS if kw in text)
    if angry_count >= 2:
        sentiment = "angry"
    elif neg_count > pos_count:
        sentiment = "negative"
    elif pos_count > 0 and neg_count == 0:
        sentiment = "positive"

    entities = {
        "dates": list(set(_DATE_RE.findall(text)))[:10],
        "amounts": list(set(_AMOUNT_RE.findall(text)))[:10],
        "contacts": list(set(_EMAIL_RE.findall(body or "") + _PHONE_RE.findall(body or "")))[:10],
        "summary": (subject or body[:120])[:300],
    }
    return category, urgency, entities, sentiment


# ---- Sentiment keyword lists for rule-based fallback ----
ANGRY_KEYWORDS = [
    "furious", "outraged", "unacceptable", "disgusted", "ridiculous",
    "worst", "terrible", "scam", "lawyer", "sue", "complaint",
    "disappointed", "frustrated", "angry", "fed up", "enough",
]
NEGATIVE_KEYWORDS = [
    "problem", "issue", "broken", "fail", "error", "can't", "cannot",
    "difficult", "sorry", "unfortunately", "regret", "delay", "late",
    "missing", "lost", "wrong", "bad", "poor", "concern", "worried",
]
POSITIVE_KEYWORDS = [
    "thank", "great", "excellent", "wonderful", "pleased", "happy",
    "appreciate", "love", "amazing", "fantastic", "perfect", "congratulations",
    "excited", "looking forward", "well done", "impressed",
]
