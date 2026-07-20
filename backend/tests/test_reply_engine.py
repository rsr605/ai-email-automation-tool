"""Unit tests for the reply engine template fallback."""
from __future__ import annotations

import pytest


@pytest.fixture(autouse=True)
def disable_llm(monkeypatch):
    """Ensure rule-based path (no network calls during unit tests).

    We import generate_replies INSIDE the fixture (after patching) so the
    module-level names it captured point at our stubs.
    """
    # Patch the source module's client functions first.
    from app.ai import client
    monkeypatch.setattr(client, "_get_client", lambda: None)
    monkeypatch.setattr(client, "_client", None)
    monkeypatch.setattr(client, "_client_initialized", True)
    monkeypatch.setattr(client, "llm_available", lambda: False)
    monkeypatch.setattr(client, "chat_json", lambda *a, **k: None)
    # Patch the bound names in reply_engine and categorizer too.
    from app.ai import reply_engine, categorizer
    monkeypatch.setattr(reply_engine, "llm_available", lambda: False)
    monkeypatch.setattr(reply_engine, "chat_json", lambda *a, **k: None)
    monkeypatch.setattr(categorizer, "llm_available", lambda: False)
    monkeypatch.setattr(categorizer, "chat_json", lambda *a, **k: None)


def test_returns_at_least_one_draft():
    from app.ai.reply_engine import generate_replies
    drafts = generate_replies("Hello", "Just checking in.", "jane@example.com")
    assert len(drafts) >= 1


def test_all_three_tones_by_default():
    from app.ai.reply_engine import generate_replies
    drafts = generate_replies("Subject", "Body", "John Doe <john@x.com>")
    tones = [d[1] for d in drafts]
    assert "professional" in tones
    assert "friendly" in tones
    assert "concise" in tones
    assert len(drafts) == 3


def test_drafts_marked_not_ai_when_llm_disabled():
    from app.ai.reply_engine import generate_replies
    drafts = generate_replies("Subject", "Body", "jane@example.com")
    for body, tone, ai_used in drafts:
        assert ai_used is False, f"tone={tone} unexpectedly marked AI-used"


def test_first_name_extraction_from_name():
    from app.ai.reply_engine import _extract_first_name
    assert _extract_first_name("Jane Doe <jane@x.com>") == "Jane"
    assert _extract_first_name("John Smith") == "John"


def test_first_name_extraction_from_email():
    from app.ai.reply_engine import _extract_first_name
    assert _extract_first_name("jane.doe@example.com") == "Jane"


def test_first_name_extraction_empty():
    from app.ai.reply_engine import _extract_first_name
    assert _extract_first_name("") == "there"


def test_draft_body_is_non_empty():
    from app.ai.reply_engine import generate_replies
    drafts = generate_replies("Subject", "Body text here", "John Doe")
    for body, tone, ai_used in drafts:
        assert len(body) > 10, f"tone={tone} body too short: {body!r}"
        assert tone in ("professional", "friendly", "concise")
