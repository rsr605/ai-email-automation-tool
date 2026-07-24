"""Conversational Inbox AI Chat — natural language Q&A about emails."""
from __future__ import annotations

import logging
from typing import Optional

from app.ai.client import chat_json, llm_available

logger = logging.getLogger("app.ai.inbox_chat")


def process_chat_query(
    query: str,
    *,
    email_context: list[dict],
    user_name: str = "",
) -> Optional[dict]:
    """Process a natural language question about the user's emails.

    Args:
        query: The user's question (e.g. "What did Sarah say about the budget?")
        email_context: List of email summaries {id, sender, subject, body_preview, date}
        user_name: The user's name for personalization

    Returns:
        dict with:
          answer: str — natural language response
          related_email_ids: list[int] — emails referenced in the answer
    """
    if not llm_available():
        return _search_fallback(query, email_context)

    # Build condensed context for the LLM
    context_lines = []
    for em in email_context[:30]:  # cap at 30 emails for token budget
        context_lines.append(
            f"[{em['id']}] From: {em.get('sender', '?')} | "
            f"Subject: {em.get('subject', '?')} | "
            f"Date: {em.get('date', '?')} | "
            f"Preview: {em.get('body_preview', '')[:200]}"
        )
    context = "\n".join(context_lines)

    prompt = [
        {
            "role": "system",
            "content": (
                "You are MailMind, an AI assistant that helps users understand and manage "
                f"their inbox. The user is {user_name or 'the user'}. "
                "Answer questions about their emails based on the provided context. "
                "Be concise and helpful. If the answer isn't in the context, say so.\n"
                "Respond as JSON: {"
                "\"answer\": \"your response\", "
                "\"related_email_ids\": [list of email IDs referenced]}"
            ),
        },
        {
            "role": "user",
            "content": f"Question: {query}\n\nEmail context:\n{context}",
        },
    ]

    result = chat_json(prompt, temperature=0.4, max_tokens=600)
    if result and result.get("answer"):
        related_ids = result.get("related_email_ids", [])
        # Sanitize: only keep valid integers
        clean_ids = [int(i) for i in related_ids if isinstance(i, (int, float)) or (isinstance(i, str) and i.isdigit())]
        result["related_email_ids"] = clean_ids[:10]
        logger.info("Chat answer: %s (related: %s)", result["answer"][:80], clean_ids)
        return result

    return _search_fallback(query, email_context)


def _search_fallback(query: str, email_context: list[dict]) -> dict:
    """Simple keyword search fallback when LLM is unavailable."""
    query_lower = query.lower()
    keywords = [w for w in query_lower.split() if len(w) > 2]

    matched = []
    for em in email_context:
        searchable = f"{em.get('sender', '')} {em.get('subject', '')} {em.get('body_preview', '')}".lower()
        if any(kw in searchable for kw in keywords):
            matched.append(em)

    if not matched:
        return {
            "answer": f"I couldn't find any emails matching '{query}'. Try different keywords.",
            "related_email_ids": [],
        }

    top = matched[:5]
    summary_lines = [f"• {em.get('subject', '(no subject)')} — from {em.get('sender', '?')}" for em in top]
    return {
        "answer": f"Here are {len(matched)} email(s) matching your query:\n\n" + "\n".join(summary_lines),
        "related_email_ids": [em["id"] for em in top if "id" in em],
    }
