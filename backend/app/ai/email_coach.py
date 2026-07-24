"""AI Email Coach — scores reply drafts on tone, clarity, length, persuasiveness."""
from __future__ import annotations

import logging
from typing import Optional

from app.ai.client import chat_json, llm_available

logger = logging.getLogger("app.ai.email_coach")


def score_reply(
    draft: str,
    *,
    original_subject: str = "",
    original_body: str = "",
    recipient: str = "",
    tone: str = "professional",
) -> Optional[dict]:
    """Score a reply draft. Returns dict with:
    overall: 0-100
    tone_score: 0-100
    clarity_score: 0-100
    length_score: 0-100
    persuasiveness_score: 0-100
    suggestions: list[str]
    """
    if not llm_available():
        return _score_heuristic(draft)

    prompt = [
        {
            "role": "system",
            "content": (
                "You are an expert email communication coach. Score this reply draft "
                "on four dimensions (0-100 each) and provide actionable suggestions.\n"
                "Scoring criteria:\n"
                "- tone: matches desired tone, professional, not aggressive\n"
                "- clarity: easy to understand, well-structured, no ambiguity\n"
                "- length: appropriate length — not too short (rude) or too long (rambling)\n"
                "- persuasiveness: effective at achieving its goal\n"
                "Respond as JSON: {"
                "\"overall\": number, "
                "\"tone_score\": number, "
                "\"clarity_score\": number, "
                "\"length_score\": number, "
                "\"persuasiveness_score\": number, "
                "\"suggestions\": [\"tip1\", \"tip2\"]}"
            ),
        },
        {
            "role": "user",
            "content": (
                f"Desired tone: {tone}\n"
                f"To: {recipient or 'colleague'}\n"
                f"Original subject: {original_subject}\n"
                f"Original message (first 500 chars): {original_body[:500]}\n\n"
                f"Reply draft:\n{draft}"
            ),
        },
    ]

    result = chat_json(prompt, temperature=0.3, max_tokens=400)
    if result and "overall" in result:
        # Validate scores are in range
        for key in ("overall", "tone_score", "clarity_score", "length_score", "persuasiveness_score"):
            if key in result:
                result[key] = max(0, min(100, int(result[key])))
        if "suggestions" not in result:
            result["suggestions"] = []
        logger.info("Coach score: overall=%d", result["overall"])
        return result

    return _score_heuristic(draft)


def _score_heuristic(draft: str) -> dict:
    """Rule-based scoring when LLM unavailable."""
    word_count = len(draft.split())

    # Length score: ideal is 30-120 words
    if word_count < 10:
        length_score = 30
        length_note = "Very short — may seem abrupt"
    elif word_count < 30:
        length_score = 60
        length_note = "Slightly brief"
    elif word_count <= 120:
        length_score = 90
        length_note = "Good length"
    elif word_count <= 200:
        length_score = 70
        length_note = "A bit long"
    else:
        length_score = 45
        length_note = "Too long — consider trimming"

    # Tone score: check for aggressive patterns
    aggressive = any(w in draft.lower() for w in ["!!!", "asap", "immediately", "must", "wrong"])
    if aggressive:
        tone_score = 55
        tone_note = "May come across as aggressive"
    else:
        tone_score = 80
        tone_note = "Professional tone"

    # Clarity: check structure
    has_greeting = any(draft.lower().strip().startswith(g) for g in ["hi", "hey", "hello", "dear", "thanks"])
    has_closing = any(draft.lower().rstrip().endswith(c) for c in ["regards", "thanks", "best", "cheers", "sincerely"])
    clarity_score = 60
    if has_greeting:
        clarity_score += 10
    if has_closing:
        clarity_score += 10
    if word_count > 5:
        clarity_score = min(100, clarity_score + 10)

    # Persuasiveness baseline
    persuasiveness_score = 65

    suggestions = []
    if length_score < 60:
        suggestions.append(length_note)
    if tone_score < 60:
        suggestions.append(tone_note)
    if not has_greeting:
        suggestions.append("Consider adding a greeting")
    if not has_closing:
        suggestions.append("Consider adding a closing")

    if not suggestions:
        suggestions.append("Looks good — ready to send!")

    overall = int((tone_score + clarity_score + length_score + persuasiveness_score) / 4)

    return {
        "overall": overall,
        "tone_score": tone_score,
        "clarity_score": clarity_score,
        "length_score": length_score,
        "persuasiveness_score": persuasiveness_score,
        "suggestions": suggestions,
    }
