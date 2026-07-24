"""AI Ghostwriter — learns the user's writing style and generates voice-matched replies."""
from __future__ import annotations

import logging
from typing import Optional

from app.ai.client import chat_json, llm_available

logger = logging.getLogger("app.ai.ghostwriter")


def analyze_voice(replies: list[str]) -> Optional[dict]:
    """Analyze past replies to build a writing-style profile.

    Returns a dict with:
      formality: "formal" | "business-casual" | "casual"
      avg_length: "short" | "medium" | "long"
      tone_traits: list[str] (e.g. ["warm", "direct", "uses_emoji"])
      common_phrases: list[str]
      signature_opening: str | None
      signature_closing: str | None
    """
    if not llm_available() or len(replies) < 2:
        return _heuristic_voice(replies)

    sample = "\n---\n".join(replies[-15:])  # last 15 replies
    prompt = [
        {
            "role": "system",
            "content": (
                "You are a writing style analyst. Analyze the following collection of "
                "a person's email replies and extract their writing style signature. "
                "Respond as JSON with these keys: "
                "formality (one of: formal, business-casual, casual), "
                "avg_length (one of: short, medium, long), "
                "tone_traits (array of 3-5 short descriptors), "
                "common_phrases (array of phrases they frequently use), "
                "signature_opening (their typical greeting or null), "
                "signature_closing (their typical sign-off or null)."
            ),
        },
        {"role": "user", "content": f"Here are my past replies:\n\n{sample}"},
    ]

    result = chat_json(prompt, temperature=0.3, max_tokens=400)
    if result:
        logger.info("Voice profile generated via LLM: formality=%s", result.get("formality"))
        return result

    return _heuristic_voice(replies)


def _heuristic_voice(replies: list[str]) -> dict:
    """Simple rule-based fallback when no LLM."""
    if not replies:
        return {
            "formality": "business-casual",
            "avg_length": "medium",
            "tone_traits": ["professional", "clear"],
            "common_phrases": [],
            "signature_opening": None,
            "signature_closing": None,
        }

    avg_words = sum(len(r.split()) for r in replies) / len(replies)
    if avg_words < 50:
        avg_length = "short"
    elif avg_words < 150:
        avg_length = "medium"
    else:
        avg_length = "long"

    # Check for emojis and casual markers
    has_emoji = any(ord(c) > 0x1F000 for r in replies for c in r)
    traits = ["professional"]
    if has_emoji:
        traits.append("friendly")
    traits.append("concise" if avg_length == "short" else "thorough")

    # Look for common openings
    openings = {}
    for r in replies:
        first_line = r.strip().split("\n")[0].lower()
        for opener in ["hi ", "hey ", "dear ", "hello ", "thanks"]:
            if first_line.startswith(opener):
                openings[opener] = openings.get(opener, 0) + 1

    signature_opening = max(openings, key=openings.get) if openings else None

    return {
        "formality": "business-casual",
        "avg_length": avg_length,
        "tone_traits": traits,
        "common_phrases": [],
        "signature_opening": signature_opening,
        "signature_closing": None,
    }


def generate_voice_matched_reply(
    email_subject: str,
    email_body: str,
    email_sender: str,
    voice_profile: dict,
    *,
    tone: str = "professional",
) -> Optional[str]:
    """Generate a reply in the user's personal writing style."""
    if not llm_available():
        return None

    style_desc = (
        f"Writing style: {voice_profile.get('formality', 'business-casual')}, "
        f"length: {voice_profile.get('avg_length', 'medium')}, "
        f"traits: {', '.join(voice_profile.get('tone_traits', ['professional']))}. "
        f"Opening: {voice_profile.get('signature_opening') or 'natural'}. "
        f"Closing: {voice_profile.get('signature_closing') or 'natural'}."
    )
    if voice_profile.get("common_phrases"):
        style_desc += f" Naturally use phrases like: {', '.join(voice_profile['common_phrases'][:3])}."

    prompt = [
        {
            "role": "system",
            "content": (
                f"You are writing as THIS specific person. {style_desc}\n"
                "Write a reply that matches their voice exactly — same formality, "
                "length, and vocabulary. Do NOT sound like generic AI. "
                "Respond as JSON: {\"reply\": \"the reply text\"}."
            ),
        },
        {
            "role": "user",
            "content": (
                f"From: {email_sender}\n"
                f"Subject: {email_subject}\n"
                f"Message: {email_body[:1500]}\n\n"
                f"Write a reply in MY voice. Tone: {tone}."
            ),
        },
    ]

    result = chat_json(prompt, temperature=0.6, max_tokens=500)
    if result and result.get("reply"):
        return result["reply"].strip()

    return None
