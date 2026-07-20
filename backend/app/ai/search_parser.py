"""Natural-language search query parser (AI-first, rule-based fallback).

Parses a free-text search query like "urgent billing emails from last week"
into structured :class:`SearchFilters` that the email service can apply as
DB filters.
"""
from __future__ import annotations

import logging
import re
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Optional

from app.ai.client import chat_json, llm_available  # noqa: F401 — re-exported

logger = logging.getLogger("app.ai.search_parser")

# ---------------------------------------------------------------------------
# Constants — kept in sync with the seeded categories / email statuses.
# ---------------------------------------------------------------------------
VALID_CATEGORIES = (
    "work", "personal", "billing", "support",
    "marketing", "social", "security", "other",
)
VALID_URGENCIES = ("low", "normal", "high", "urgent")
VALID_STATUSES = ("pending", "analyzed", "responded")


# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------
@dataclass
class SearchFilters:
    """Structured representation of a parsed search query."""

    category: Optional[str] = None
    urgency: Optional[str] = None
    status: Optional[str] = None
    keywords: list[str] = field(default_factory=list)
    since: Optional[str] = None       # ISO date YYYY-MM-DD (inclusive)
    until: Optional[str] = None       # ISO date YYYY-MM-DD (inclusive)
    limit: int = 50

    def to_dict(self) -> dict:
        """Return only non-None / non-empty fields (for UI transparency)."""
        out: dict = {}
        for key in ("category", "urgency", "status", "keywords", "since", "until"):
            val = getattr(self, key)
            if val is None:
                continue
            if isinstance(val, list) and not val:
                continue
            out[key] = val
        return out


# ---------------------------------------------------------------------------
# Rule-based fallback
# ---------------------------------------------------------------------------
_STOPWORDS = frozenset({
    "email", "emails", "mail", "mails", "message", "messages",
    "about", "from", "with", "the", "a", "an", "and", "or", "of",
    "to", "in", "for", "on", "is", "are", "was", "were",
    "show", "find", "get", "all", "please", "search",
    "received", "need", "needing", "that", "this", "have",
})

# (keyword, mapped_urgency) — checked in priority order.
_URGENCY_KEYWORDS: list[tuple[str, str]] = [
    ("urgent", "urgent"),
    ("asap", "urgent"),
    ("emergency", "urgent"),
    ("critical", "urgent"),
    ("high", "high"),
    ("important", "high"),
    ("priority", "high"),
    ("normal", "normal"),
    ("low", "low"),
]

# (keyword, mapped_status) — checked in priority order.
_STATUS_KEYWORDS: list[tuple[str, str]] = [
    ("unanswered", "pending"),
    ("unreplied", "pending"),
    ("pending", "pending"),
    ("replied", "responded"),
    ("responded", "responded"),
    ("answered", "responded"),
]


def _parse_dates(text: str, now: datetime) -> tuple[Optional[str], Optional[str], str]:
    """Extract a date range from *text*.

    Returns ``(since, until, remaining_text)`` where the matched date
    expression has been stripped from *remaining_text*.
    """
    # "last week" / "past week"
    m = re.search(r"\b(?:last|past)\s+week\b", text)
    if m:
        since = (now - timedelta(days=7)).strftime("%Y-%m-%d")
        until = now.strftime("%Y-%m-%d")
        return since, until, text[: m.start()] + " " + text[m.end():]

    # "last N days" / "past N days"
    m = re.search(r"\b(?:last|past)\s+(\d+)\s+days?\b", text)
    if m:
        n = int(m.group(1))
        since = (now - timedelta(days=n)).strftime("%Y-%m-%d")
        until = now.strftime("%Y-%m-%d")
        return since, until, text[: m.start()] + " " + text[m.end():]

    # "today"
    if re.search(r"\btoday\b", text):
        today = now.strftime("%Y-%m-%d")
        text = re.sub(r"\btoday\b", " ", text)
        return today, today, text

    # "this week"
    m = re.search(r"\bthis\s+week\b", text)
    if m:
        start = now - timedelta(days=now.weekday())
        since = start.strftime("%Y-%m-%d")
        until = now.strftime("%Y-%m-%d")
        return since, until, text[: m.start()] + " " + text[m.end():]

    # "this month"
    m = re.search(r"\bthis\s+month\b", text)
    if m:
        since = now.replace(day=1).strftime("%Y-%m-%d")
        until = now.strftime("%Y-%m-%d")
        return since, until, text[: m.start()] + " " + text[m.end():]

    # "last month" / "past month"
    m = re.search(r"\b(?:last|past)\s+month\b", text)
    if m:
        first_of_this = now.replace(day=1)
        end_of_last = first_of_this - timedelta(days=1)
        since = end_of_last.replace(day=1).strftime("%Y-%m-%d")
        until = end_of_last.strftime("%Y-%m-%d")
        return since, until, text[: m.start()] + " " + text[m.end():]

    return None, None, text


def _parse_with_rules(query: str, now: datetime) -> SearchFilters:
    """Rule-based heuristic parser — always returns a valid result, never raises."""
    text = (query or "").lower().strip()
    if not text:
        return SearchFilters()

    consumed: set[str] = set()

    # --- Category (exact word match) ---
    category: Optional[str] = None
    for cat in VALID_CATEGORIES:
        if re.search(r"\b" + re.escape(cat) + r"\b", text):
            category = cat
            consumed.add(cat)
            break

    # --- Urgency ---
    urgency: Optional[str] = None
    for kw, urg in _URGENCY_KEYWORDS:
        if re.search(r"\b" + re.escape(kw) + r"\b", text):
            urgency = urg
            consumed.add(kw)
            break

    # --- Status ---
    status: Optional[str] = None
    for kw, st in _STATUS_KEYWORDS:
        if re.search(r"\b" + re.escape(kw) + r"\b", text):
            status = st
            consumed.add(kw)
            break

    # --- Date range (modifies *text* in place, removing matched expr) ---
    since, until, text = _parse_dates(text, now)

    # --- Keywords: remaining meaningful tokens ---
    tokens = re.findall(r"[a-z0-9]+", text)
    keywords = [
        t for t in tokens
        if t not in _STOPWORDS and t not in consumed
        and t not in VALID_CATEGORIES and t not in VALID_URGENCIES
    ]

    return SearchFilters(
        category=category,
        urgency=urgency,
        status=status,
        keywords=keywords,
        since=since,
        until=until,
    )


# ---------------------------------------------------------------------------
# AI path
# ---------------------------------------------------------------------------
_SYSTEM_PROMPT = (
    "You are a search query parser for an email inbox. "
    "Parse the user's natural-language query into structured filters.\n"
    f"category must be one of: {', '.join(VALID_CATEGORIES)} (or null).\n"
    f"urgency must be one of: {', '.join(VALID_URGENCIES)} (or null).\n"
    f"status must be one of: {', '.join(VALID_STATUSES)} (or null).\n"
    "since / until are ISO dates (YYYY-MM-DD) or null.\n"
    "keywords is an array of significant search terms from the query.\n"
    "Respond as JSON with keys: category, urgency, status, keywords, since, until."
)


def _parse_with_ai(query: str) -> Optional[dict]:
    """Ask the LLM to parse *query*. Returns the parsed dict or ``None``."""
    messages = [
        {"role": "system", "content": _SYSTEM_PROMPT},
        {"role": "user", "content": query},
    ]
    return chat_json(messages, temperature=0.1, max_tokens=300)


def _filters_from_llm(data: dict, original_query: str) -> Optional[SearchFilters]:
    """Build :class:`SearchFilters` from LLM output.

    Returns ``None`` when the LLM produced nothing usable, signalling the
    caller to fall back to rule-based parsing (or keyword-only search).
    """
    category = str(data.get("category") or "").strip().lower()
    category = category if category in VALID_CATEGORIES else None

    urgency = str(data.get("urgency") or "").strip().lower()
    urgency = urgency if urgency in VALID_URGENCIES else None

    status = str(data.get("status") or "").strip().lower()
    status = status if status in VALID_STATUSES else None

    keywords = [
        str(k).strip().lower()
        for k in (data.get("keywords") or [])
        if str(k).strip()
    ]

    since = _coerce_date(data.get("since"))
    until = _coerce_date(data.get("until"))

    # If the LLM returned nothing useful, signal a fallback.
    if not any((category, urgency, status, keywords, since, until)):
        return None

    return SearchFilters(
        category=category,
        urgency=urgency,
        status=status,
        keywords=keywords,
        since=since,
        until=until,
    )


def _coerce_date(val: object) -> Optional[str]:
    """Validate and normalise a date value to ``YYYY-MM-DD`` or ``None``."""
    if not val:
        return None
    s = str(val).strip()
    try:
        datetime.strptime(s, "%Y-%m-%d")
        return s
    except ValueError:
        return None


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------
def parse_search_query(query: str, *, now: Optional[datetime] = None) -> SearchFilters:
    """Parse a natural-language search query into :class:`SearchFilters`.

    Tries the AI path first (if the LLM is available); falls back to
    rule-based heuristics on any failure. **Never raises.**
    """
    now = now or datetime.utcnow()
    query = (query or "").strip()

    if not query:
        return SearchFilters()

    # --- AI path ---
    if llm_available():
        try:
            data = _parse_with_ai(query)
            if data is not None:
                filters = _filters_from_llm(data, query)
                if filters is not None:
                    return filters
                # LLM returned data but nothing usable → treat whole query
                # as a single keyword search phrase.
                return SearchFilters(keywords=[query.lower()])
            # chat_json returned None → fall through to rules.
        except Exception as exc:  # pragma: no cover — defensive
            logger.warning("AI search parse failed, falling back to rules: %s", exc)

    # --- Rule-based fallback ---
    return _parse_with_rules(query, now)
