"""AI email summarization and intent detection."""
from __future__ import annotations

import logging
from typing import Optional

from app.ai.client import chat_json, llm_available

logger = logging.getLogger("app.ai.summarizer")


VALID_INTENTS = (
    "request_meeting", "request_info", "request_payment", "request_action",
    "file_complaint", "provide_info", "send_document", "confirm_agreement",
    "follow_up", "introduction", "newsletter", "notification", "other",
)

_INTENT_LABELS = {
    "request_meeting": "📅 Requesting Meeting",
    "request_info": "❓ Requesting Information",
    "request_payment": "💰 Requesting Payment",
    "request_action": "⚡ Requesting Action",
    "file_complaint": "⚠️ Filing Complaint",
    "provide_info": "📋 Providing Information",
    "send_document": "📎 Sending Document",
    "confirm_agreement": "✅ Confirming Agreement",
    "follow_up": "🔁 Following Up",
    "introduction": "👋 Introduction",
    "newsletter": "📰 Newsletter",
    "notification": "🔔 Notification",
    "other": "💬 Other",
}


def get_intent_label(intent: str) -> str:
    return _INTENT_LABELS.get(intent, "💬 Other")


def detect_intent(subject: str, body: str) -> tuple[str, bool]:
    """
    Detect the sender's intent/purpose.
    Returns (intent_name, ai_used).
    """
    if llm_available():
        try:
            result = _detect_intent_with_ai(subject, body)
            if result is not None:
                return result, True
        except Exception as exc:  # pragma: no cover
            logger.warning("AI intent detection failed: %s", exc)

    intent = _detect_intent_rules(subject, body)
    return intent, False


def _detect_intent_with_ai(subject: str, body: str) -> Optional[str]:
    messages = [
        {
            "role": "system",
            "content": (
                "You are an email intent classifier. Determine what the sender wants.\n"
                f"intent must be one of: {', '.join(VALID_INTENTS)}.\n"
                "Respond as JSON with key: intent"
            ),
        },
        {
            "role": "user",
            "content": f"Subject: {subject or '(no subject)'}\n\nBody:\n{body[:2000]}",
        },
    ]
    data = chat_json(messages, temperature=0.1, max_tokens=100)
    if not data:
        return None
    intent = str(data.get("intent", "other")).strip().lower()
    return intent if intent in VALID_INTENTS else "other"


def _detect_intent_rules(subject: str, body: str) -> str:
    text = f"{subject or ''} {body or ''}".lower()

    rules = [
        (("meeting", "schedule", "call", "appointment", "calendar", "available on", "let's meet"),
         "request_meeting"),
        (("invoice", "payment", "pay", "bill", "balance due", "amount owed", "remittance"),
         "request_payment"),
        (("complaint", "unhappy", "dissatisfied", "frustrated", "unacceptable", "terrible service"),
         "file_complaint"),
        (("attached", "enclosed", "here is the", "please find", "sending you"),
         "send_document"),
        (("confirm", "agreed", "looks good", "approved", "proceed"),
         "confirm_agreement"),
        (("unsubscribe", "newsletter", "digest", "weekly update", "monthly summary"),
         "newsletter"),
        (("introduce", "reaching out", "my name is", "connect with you", "got your contact"),
         "introduction"),
        (("following up", "checking in", "circling back", "any update", "haven't heard"),
         "follow_up"),
        (("alert", "notification", "your account", "security", "password reset", "verification"),
         "notification"),
        (("can you", "could you", "please provide", "need the", "looking for", "what is"),
         "request_info"),
        (("action required", "please review", "need you to", "urgent action", "complete by"),
         "request_action"),
        (("here is", "as discussed", "for your reference", "fyi", "per our"),
         "provide_info"),
    ]
    for keywords, intent in rules:
        if any(kw in text for kw in keywords):
            return intent
    return "other"


def summarize(subject: str, body: str) -> tuple[str, bool]:
    """
    Generate a 2-3 sentence summary of an email.
    Returns (summary_text, ai_used).
    """
    if llm_available():
        try:
            result = _summarize_with_ai(subject, body)
            if result is not None:
                return result, True
        except Exception as exc:  # pragma: no cover
            logger.warning("AI summarize failed: %s", exc)

    # Fallback: take first 2 sentences
    text = body.strip()
    sentences = []
    current = ""
    for char in text:
        current += char
        if char in ".!?" and len(current.strip()) > 20:
            sentences.append(current.strip())
            if len(sentences) >= 2:
                break
            current = ""
    summary = " ".join(sentences) if sentences else text[:200]
    return summary[:300], False


def _summarize_with_ai(subject: str, body: str) -> Optional[str]:
    messages = [
        {
            "role": "system",
            "content": (
                "You are an email summarizer. Summarize this email in 2-3 sentences. "
                "Focus on what the sender wants, key dates, and any action items. "
                "Be concise and factual. Respond as JSON with key: summary"
            ),
        },
        {
            "role": "user",
            "content": f"Subject: {subject or '(no subject)'}\n\nBody:\n{body[:3000]}",
        },
    ]
    data = chat_json(messages, temperature=0.2, max_tokens=200)
    if not data:
        return None
    return str(data.get("summary", "")).strip()[:500]
