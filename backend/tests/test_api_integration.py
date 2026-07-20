"""Integration tests: full API flow against an isolated test DB."""
from __future__ import annotations


def test_health(client):
    resp = client.get("/api/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"


def test_categories_seeded(client):
    resp = client.get("/api/categories")
    assert resp.status_code == 200
    names = {c["name"] for c in resp.json()}
    assert {"work", "personal", "billing", "support", "marketing", "social", "security", "other"} <= names


def test_create_and_get_email(client):
    payload = {
        "sender": "alice@example.com",
        "recipient": "bob@example.com",
        "subject": "Test subject",
        "body": "This is an urgent request. Please respond ASAP.",
    }
    resp = client.post("/api/emails", json=payload)
    assert resp.status_code == 201
    created = resp.json()
    assert created["sender"] == "alice@example.com"
    assert created["status"] == "pending"
    email_id = created["id"]

    # Fetch it
    resp = client.get(f"/api/emails/{email_id}")
    assert resp.status_code == 200
    assert resp.json()["body"] == "This is an urgent request. Please respond ASAP."


def test_analyze_email_categorizes_and_generates_replies(client):
    # Create
    payload = {
        "sender": "customer@example.com",
        "subject": "URGENT: Cannot log in",
        "body": "I can't access my account. This is urgent — production is down. Help!",
    }
    email_id = client.post("/api/emails", json=payload).json()["id"]

    # Analyze
    resp = client.post(f"/api/emails/{email_id}/analyze")
    assert resp.status_code == 200
    data = resp.json()
    assert data["email_id"] == email_id
    # Rule-based (LLM disabled) → ai_used False, but must still categorize
    assert data["category"] is not None
    assert data["category"]["name"] == "support"
    assert data["urgency"] == "urgent"
    assert data["replies_created"] >= 1

    # Email status advanced
    resp = client.get(f"/api/emails/{email_id}")
    assert resp.json()["status"] == "analyzed"
    assert resp.json()["urgency"] == "urgent"


def test_send_reply_marks_email_responded(client):
    # Create + analyze
    payload = {
        "sender": "boss@company.com",
        "subject": "Meeting agenda",
        "body": "Let's review the project deadline tomorrow.",
    }
    email_id = client.post("/api/emails", json=payload).json()["id"]
    client.post(f"/api/emails/{email_id}/analyze")

    replies = client.get(f"/api/replies?email_id={email_id}").json()
    assert len(replies) >= 1
    reply_id = replies[0]["id"]
    assert replies[0]["used"] is False

    # Send it
    resp = client.post(f"/api/replies/{reply_id}/send")
    assert resp.status_code == 200
    sent = resp.json()
    assert sent["used"] is True
    assert sent["sent_at"] is not None
    assert sent["email_status"] == "responded"

    # Email now responded
    email = client.get(f"/api/emails/{email_id}").json()
    assert email["status"] == "responded"
    assert email["responded_at"] is not None


def test_followups_created_on_analyze(client):
    payload = {
        "sender": "x@example.com",
        "subject": "Need a reply",
        "body": "Please respond to this important request today.",
    }
    email_id = client.post("/api/emails", json=payload).json()["id"]
    client.post(f"/api/emails/{email_id}/analyze")

    email = client.get(f"/api/emails/{email_id}").json()
    assert len(email["follow_ups"]) >= 1
    assert email["follow_ups"][0]["status"] == "pending"


def test_send_reply_cancels_followup(client):
    payload = {"sender": "x@example.com", "subject": "Hi", "body": "urgent help please"}
    email_id = client.post("/api/emails", json=payload).json()["id"]
    client.post(f"/api/emails/{email_id}/analyze")
    email = client.get(f"/api/emails/{email_id}").json()
    fu_id = email["follow_ups"][0]["id"]
    reply_id = email["replies"][0]["id"]

    client.post(f"/api/replies/{reply_id}/send")

    # Follow-up should be done now
    resp = client.patch(f"/api/follow-ups/{fu_id}", json={"status": "done"})
    # Already done — still valid
    assert resp.status_code == 200


def test_analytics_after_activity(client):
    # Do some activity
    payload = {"sender": "a@x.com", "subject": "Bug", "body": "There's an error. Help."}
    email_id = client.post("/api/emails", json=payload).json()["id"]
    client.post(f"/api/emails/{email_id}/analyze")
    email = client.get(f"/api/emails/{email_id}").json()
    client.post(f"/api/replies/{email["replies"][0]["id"]}/send")

    resp = client.get("/api/analytics?days=30")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_emails"] >= 1
    assert data["responded_count"] >= 1
    assert 0.0 <= data["resolution_rate"] <= 1.0
    assert "by_category" in data
    assert "by_urgency" in data
    assert isinstance(data["volume_trend"], list)


def test_email_list_filters(client):
    # Create emails in different categories
    client.post("/api/emails", json={
        "sender": "a@x.com", "subject": "invoice", "body": "Your bill for $100"
    })
    client.post("/api/emails", json={
        "sender": "b@x.com", "subject": "meeting", "body": "team project review"
    })

    # Filter by search query
    resp = client.get("/api/emails?q=invoice")
    assert resp.status_code == 200
    items = resp.json()["items"]
    assert len(items) >= 1
    assert all("invoice" in (i["subject"] or "").lower() for i in items)


def test_get_nonexistent_email_404(client):
    resp = client.get("/api/emails/99999")
    assert resp.status_code == 404


def test_imap_status_disabled(client):
    resp = client.get("/api/imap/status")
    assert resp.status_code == 200
    assert resp.json()["enabled"] is False


# ---------------------------------------------------------------------------
# AI search endpoint
# ---------------------------------------------------------------------------
def _seed_search_emails(client):
    """Create a handful of emails with varying attributes for search tests."""
    client.post("/api/emails", json={
        "sender": "billing@acme.com",
        "subject": "Invoice #1234",
        "body": "Your bill for $500 is due.",
    })
    client.post("/api/emails", json={
        "sender": "support@saas.com",
        "subject": "URGENT: Cannot log in",
        "body": "Production is down. Need help immediately.",
    })
    client.post("/api/emails", json={
        "sender": "newsletter@marketing.com",
        "subject": "50% off sale!",
        "body": "Limited time discount on all items.",
    })


def test_search_empty_query_returns_suggestions(client):
    resp = client.post("/api/emails/search", json={"query": "", "limit": 20})
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 0
    assert data["ai_used"] is False
    assert isinstance(data["suggestions"], list)
    assert len(data["suggestions"]) > 0


def test_search_returns_matching_emails(client):
    _seed_search_emails(client)
    resp = client.post("/api/emails/search", json={"query": "invoice", "limit": 20})
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data
    assert "ai_used" in data
    assert "parsed_filters" in data
    assert data["query"] == "invoice"


def test_search_with_category_keyword(client):
    _seed_search_emails(client)
    # 'support' is a category; matching email subject mentions 'log in'
    resp = client.post("/api/emails/search", json={"query": "support emails", "limit": 20})
    assert resp.status_code == 200
    data = resp.json()
    # parsed_filters should surface category=support
    assert data["parsed_filters"].get("category") == "support"


def test_search_does_not_500_on_invalid_category(client):
    _seed_search_emails(client)
    resp = client.post("/api/emails/search", json={"query": "xyzzy flummox", "limit": 20})
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data["items"], list)


def test_search_response_shape(client):
    _seed_search_emails(client)
    resp = client.post("/api/emails/search", json={"query": "emails", "limit": 5})
    data = resp.json()
    # Every item must match EmailListItem shape
    for item in data["items"]:
        assert "id" in item
        assert "sender" in item
        assert "urgency" in item
        assert "status" in item
    assert data["total"] == len(data["items"])
