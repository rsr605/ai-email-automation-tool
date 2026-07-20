"""Tests for the AI search parser."""
from __future__ import annotations

from datetime import datetime
from unittest.mock import patch

import pytest


@pytest.fixture()
def parser(isolated_settings):
    from app.ai import search_parser
    return search_parser


@pytest.fixture()
def fixed_now():
    """Fixed 'now' so date math is deterministic."""
    return datetime(2026, 7, 20, 12, 0, 0)


# ---------------------------------------------------------------------------
# Rule-based fallback (LLM disabled - set by isolated_settings)
# ---------------------------------------------------------------------------
def test_empty_query_returns_empty_filters(parser):
    f = parser.parse_search_query("")
    assert f.category is None
    assert f.urgency is None
    assert f.status is None
    assert f.keywords == []
    assert f.since is None
    assert f.until is None


def test_extracts_category_and_urgency(parser, fixed_now):
    f = parser.parse_search_query("urgent billing emails", now=fixed_now)
    assert f.category == "billing"
    assert f.urgency == "urgent"


def test_extracts_status_unanswered(parser, fixed_now):
    f = parser.parse_search_query("unanswered support emails", now=fixed_now)
    assert f.category == "support"
    assert f.status == "pending"  # 'unanswered' maps to pending


def test_extracts_status_responded(parser, fixed_now):
    f = parser.parse_search_query("replied work emails", now=fixed_now)
    assert f.category == "work"
    assert f.status == "responded"


def test_relative_date_last_week(parser, fixed_now):
    f = parser.parse_search_query("emails from last week", now=fixed_now)
    # last week -> since = now - 7 days
    assert f.since == "2026-07-13"
    assert f.until == "2026-07-20"


def test_relative_date_last_n_days(parser, fixed_now):
    f = parser.parse_search_query("emails from last 3 days", now=fixed_now)
    assert f.since == "2026-07-17"
    assert f.until == "2026-07-20"


def test_relative_date_today(parser, fixed_now):
    f = parser.parse_search_query("emails received today", now=fixed_now)
    assert f.since == "2026-07-20"
    assert f.until == "2026-07-20"


def test_keywords_extracted(parser, fixed_now):
    f = parser.parse_search_query("invoices about ACME corp", now=fixed_now)
    assert "invoices" in f.keywords
    assert "acme" in f.keywords


def test_never_raises_on_garbage(parser, fixed_now):
    f = parser.parse_search_query("!!! @#$ %^&*()", now=fixed_now)
    assert isinstance(f.keywords, list)


# ---------------------------------------------------------------------------
# AI path (mock chat_json)
# ---------------------------------------------------------------------------
def test_ai_parse_uses_llm_result(parser, fixed_now):
    fake_llm_output = {
        "category": "billing",
        "urgency": "high",
        "status": None,
        "keywords": ["invoice", "acme"],
        "since": "2026-07-01",
        "until": None,
    }
    with patch.object(parser, "llm_available", return_value=True), \
         patch.object(parser, "chat_json", return_value=fake_llm_output):
        f = parser.parse_search_query("high priority billing invoices", now=fixed_now)
    assert f.category == "billing"
    assert f.urgency == "high"
    assert f.keywords == ["invoice", "acme"]
    assert f.since == "2026-07-01"


def test_ai_invalid_category_coerced_to_none(parser, fixed_now):
    fake_llm_output = {
        "category": "nonexistent",
        "urgency": "super-high",
        "status": "weird-status",
        "keywords": ["hello"],
        "since": None,
        "until": None,
    }
    with patch.object(parser, "llm_available", return_value=True), \
         patch.object(parser, "chat_json", return_value=fake_llm_output):
        f = parser.parse_search_query("hello", now=fixed_now)
    assert f.category is None
    assert f.urgency is None
    assert f.status is None
    assert f.keywords == ["hello"]


def test_ai_returns_none_falls_back_to_rules(parser, fixed_now):
    with patch.object(parser, "llm_available", return_value=True), \
         patch.object(parser, "chat_json", return_value=None):
        f = parser.parse_search_query("urgent billing emails", now=fixed_now)
    assert f.category == "billing"
    assert f.urgency == "urgent"


def test_ai_empty_result_falls_back(parser, fixed_now):
    fake_llm_output = {
        "category": None,
        "urgency": None,
        "status": None,
        "keywords": [],
        "since": None,
        "until": None,
    }
    with patch.object(parser, "llm_available", return_value=True), \
         patch.object(parser, "chat_json", return_value=fake_llm_output):
        f = parser.parse_search_query("some random text", now=fixed_now)
    assert f.keywords == ["some random text"]


def test_to_dict_drops_none_and_empty(parser, fixed_now):
    f = parser.parse_search_query("urgent emails", now=fixed_now)
    d = f.to_dict()
    assert "urgency" in d and d["urgency"] == "urgent"
    assert "category" not in d  # None dropped
    assert "status" not in d
