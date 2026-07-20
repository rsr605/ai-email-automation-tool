"""Reply suggestion engine: AI-first with rule-based fallback."""
from __future__ import annotations

import logging
from typing import List

from app.ai.client import chat_json, llm_available

logger = logging.getLogger("app.ai.reply_engine")

TONES = ("professional", "friendly", "concise")


def generate_replies(
    subject: str,
    body: str,
    sender: str,
    *,
    tones: List[str] | None = None,
    category: str | None = None,
    urgency: str | None = None,
) -> List[tuple[str, str, bool]]:
    """
    Generate reply draft suggestions.

    Returns a list of (body, tone, ai_used) tuples (1-3 drafts).
    Always returns at least one draft — never raises.
    """
    tones = tones or ["professional", "friendly", "concise"]
    tones = [t for t in tones if t in TONES][:3]

    if llm_available():
        try:
            drafts = _generate_with_ai(subject, body, sender, tones, category, urgency)
            if drafts:
                return drafts
        except Exception as exc:  # pragma: no cover - defensive
            logger.warning("AI reply generation failed, falling back to templates: %s", exc)

    return _generate_template(subject, body, sender, tones, category, urgency)


def _generate_with_ai(
    subject: str,
    body: str,
    sender: str,
    tones: List[str],
    category: str | None,
    urgency: str | None,
) -> List[tuple[str, str, bool]]:
    tone_list = ", ".join(tones)
    context_bits = []
    if category:
        context_bits.append(f"category={category}")
    if urgency:
        context_bits.append(f"urgency={urgency}")
    context = ("Email context: " + ", ".join(context_bits) + ".") if context_bits else ""

    messages = [
        {
            "role": "system",
            "content": (
                "You are an email assistant drafting reply suggestions for the recipient of an incoming email. "
                "Do NOT sign the email (no 'Regards, [Your name]') — the user will add their signature. "
                "Keep each draft under 150 words, specific to the email's content, and ready to send with minor edits. "
                f"Generate one draft per requested tone: {tone_list}. "
                "Respond as JSON: {\"drafts\": [{\"tone\": \"...\", \"body\": \"...\"}, ...]}."
            ),
        },
        {
            "role": "user",
            "content": (
                f"From: {sender}\n"
                f"Subject: {subject or '(no subject)'}\n"
                f"{context}\n\n"
                f"Email body:\n{body[:2500]}"
            ),
        },
    ]
    data = chat_json(messages, temperature=0.4, max_tokens=900)
    if not data:
        return []

    drafts: List[tuple[str, str, bool]] = []
    seen_tones = set()
    for draft in data.get("drafts", []):
        tone = str(draft.get("tone", "professional")).strip().lower()
        body_text = str(draft.get("body", "")).strip()
        if tone not in TONES or not body_text:
            continue
        if tone in seen_tones:
            continue
        seen_tones.add(tone)
        drafts.append((body_text[:2000], tone, True))
    return drafts


# ---- Template fallback ----
def _generate_template(
    subject: str,
    body: str,
    sender: str,
    tones: List[str],
    category: str | None,
    urgency: str | None,
) -> List[tuple[str, str, bool]]:
    first_name = _extract_first_name(sender)
    subj = subject or "your email"
    drafts: List[tuple[str, str, bool]] = []
    for tone in tones:
        if tone == "professional":
            text = (
                f"Hi {first_name},\n\n"
                f"Thank you for your email regarding \"{subj}\". I've received your message and "
                f"will review the details and get back to you shortly with a thorough response.\n\n"
                f"Best regards,"
            )
        elif tone == "friendly":
            text = (
                f"Hi {first_name}!\n\n"
                f"Thanks so much for reaching out about \"{subj}\" — got it and I'll take a look "
                f"right away. I'll get back to you soon with everything you need.\n\n"
                f"Cheers,"
            )
        else:  # concise
            text = (
                f"Hi {first_name},\n\n"
                f"Received your email re: \"{subj}\". Reviewing now — will reply with details shortly."
            )
        drafts.append((text, tone, False))
    return drafts


def _extract_first_name(sender: str) -> str:
    """Pull a likely first name out of a sender string like 'Jane Doe <jane@x.com>'."""
    if not sender:
        return "there"
    # Strip email part if present
    name_part = sender.split("<")[0].strip().strip('"')
    if "@" in name_part:  # sender was just an email
        name_part = name_part.split("@")[0].replace(".", " ").replace("_", " ").title()
    if not name_part:
        return "there"
    return name_part.split()[0]
