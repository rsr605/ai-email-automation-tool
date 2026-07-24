"""AI Priority Scorer — assigns 0-100 importance score to incoming emails."""
from __future__ import annotations

import logging
from typing import Optional

from app.ai.client import chat_json, llm_available

logger = logging.getLogger("app.ai.priority_scorer")


def score_email(
    *,
    sender: str,
    subject: str,
    body: str,
    urgency: str = "normal",
    sentiment: Optional[str] = None,
    intent: Optional[str] = None,
    is_reply_to_user: bool = False,
    previous_interactions: int = 0,
) -> tuple[int, str]:
    """Score an email's priority 0-100. Returns (score, reason).

    Uses LLM if available, falls back to rule-based scoring.
    """
    if llm_available():
        llm_score = _score_with_llm(sender, subject, body, urgency, sentiment, intent)
        if llm_score:
            return llm_score

    return _score_heuristic(urgency, sentiment, intent, is_reply_to_user, previous_interactions)


def _score_with_llm(
    sender: str,
    subject: str,
    body: str,
    urgency: str,
    sentiment: Optional[str],
    intent: Optional[str],
) -> Optional[tuple[int, str]]:
    prompt = [
        {
            "role": "system",
            "content": (
                "You are an email prioritization engine. Score the email's importance "
                "from 0 (ignore) to 100 (must respond immediately). Consider: "
                "does it require action? Is it from an important person? "
                "Is there a deadline? Is it a complaint? Is it personal?\n"
                "Respond as JSON: {\"score\": number, \"reason\": \"one sentence\"}."
            ),
        },
        {
            "role": "user",
            "content": (
                f"Sender: {sender}\n"
                f"Subject: {subject}\n"
                f"Urgency: {urgency}\n"
                f"Sentiment: {sentiment or 'unknown'}\n"
                f"Intent: {intent or 'unknown'}\n"
                f"Body (first 500 chars): {body[:500]}"
            ),
        },
    ]

    result = chat_json(prompt, temperature=0.2, max_tokens=200)
    if result and "score" in result:
        score = max(0, min(100, int(result["score"])))
        reason = result.get("reason", "")
        logger.info("Priority score via LLM: %d (%s)", score, reason)
        return score, reason

    return None


def _score_heuristic(
    urgency: str,
    sentiment: Optional[str],
    intent: Optional[str],
    is_reply_to_user: bool,
    previous_interactions: int,
) -> tuple[int, str]:
    """Rule-based priority scoring."""
    score = 50  # baseline
    reasons = []

    # Urgency contributes most
    urgency_map = {"urgent": 35, "high": 20, "normal": 0, "low": -15}
    u = urgency_map.get(urgency, 0)
    score += u
    if u > 0:
        reasons.append(f"urgency={urgency}")

    # Complaints and angry emails get boosted
    if sentiment in ("negative", "angry"):
        score += 15
        reasons.append(f"sentiment={sentiment}")
    elif sentiment == "positive":
        score -= 5

    # Intent-based boosts
    intent_boost = {
        "request_meeting": 15,
        "request_payment": 20,
        "request_action": 15,
        "file_complaint": 25,
        "request_info": 10,
        "follow_up": 12,
        "confirm_agreement": 8,
        "provide_info": 0,
        "send_document": 5,
        "introduction": 3,
        "newsletter": -25,
        "other": 0,
    }
    if intent:
        boost = intent_boost.get(intent, 0)
        score += boost
        if boost != 0:
            reasons.append(f"intent={intent}")

    # Is this a reply to something the user sent?
    if is_reply_to_user:
        score += 15
        reasons.append("reply to you")

    # Known contact with history
    if previous_interactions > 5:
        score += 8
        reasons.append("frequent contact")
    elif previous_interactions == 0:
        score -= 3

    score = max(0, min(100, score))
    reason = ", ".join(reasons) if reasons else "baseline"
    return score, reason
