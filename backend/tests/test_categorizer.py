"""Unit tests for the rule-based email categorizer fallback."""
from __future__ import annotations

from app.ai.categorizer import _categorize_with_rules, VALID_CATEGORIES, VALID_URGENCIES


def test_billing_email():
    cat, urg, ents = _categorize_with_rules(
        "Invoice #INV-100", "Your invoice for $200.00 is attached."
    )
    assert cat == "billing"
    assert urg in VALID_URGENCIES
    assert "$200.00" in ents["amounts"] or "$200" in ents["amounts"]


def test_support_urgent():
    cat, urg, _ = _categorize_with_rules(
        "URGENT: Cannot log in", "This is urgent — production down. Please help ASAP."
    )
    assert cat == "support"
    assert urg == "urgent"


def test_security_email():
    cat, _, _ = _categorize_with_rules(
        "Suspicious login", "Please verify your identity and reset your password."
    )
    assert cat == "security"


def test_marketing_email():
    cat, _, _ = _categorize_with_rules(
        "50% OFF today!", "Biggest sale — 50% off all plans. Unsubscribe anytime."
    )
    assert cat == "marketing"


def test_work_email():
    cat, _, _ = _categorize_with_rules(
        "Q3 Budget Review", "Need your team's headcount for the project review meeting."
    )
    assert cat == "work"


def test_personal_email():
    cat, _, _ = _categorize_with_rules(
        "Lunch next week?", "Want to grab lunch with the family this weekend?"
    )
    assert cat == "personal"


def test_social_email():
    cat, _, _ = _categorize_with_rules(
        "New connection requests", "You're invited to connect on LinkedIn."
    )
    assert cat == "social"


def test_unknown_category_falls_to_other():
    cat, _, _ = _categorize_with_rules("Random subject", "Some completely neutral content about clouds.")
    assert cat == "other"


def test_urgency_high():
    _, urg, _ = _categorize_with_rules("Important", "This is important — please respond by today.")
    assert urg == "high"


def test_urgency_normal_default():
    _, urg, _ = _categorize_with_rules("Hello", "Just saying hi.")
    assert urg == "normal"


def test_entity_extraction_dates():
    _, _, ents = _categorize_with_rules("Reminder", "Due 2026-07-31. Also 01/15/2026.")
    assert len(ents["dates"]) >= 1


def test_entity_extraction_contacts():
    _, _, ents = _categorize_with_rules("Hello", "Contact me at jane@example.com or +1-555-123-4567.")
    # Either email or phone should be captured
    assert len(ents["contacts"]) >= 1


def test_category_always_valid():
    """No matter the input, category must be a known value."""
    cat, urg, _ = _categorize_with_rules("", "")
    assert cat in VALID_CATEGORIES
    assert urg in VALID_URGENCIES
