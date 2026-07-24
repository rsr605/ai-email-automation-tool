"""Tests for new features: templates, contacts, snooze/archive, bulk actions, notifications."""
from __future__ import annotations


# ---- Templates ----
def test_create_and_list_template(client, auth_headers):
    # Create
    resp = client.post("/api/templates", json={
        "name": "Meeting Confirmation",
        "subject": "Re: Meeting scheduled",
        "body": "Hi {name}, confirming our meeting.",
        "tone": "professional",
    }, headers=auth_headers)
    assert resp.status_code == 201
    tpl = resp.json()
    assert tpl["name"] == "Meeting Confirmation"
    assert tpl["id"] > 0

    # List
    resp = client.get("/api/templates", headers=auth_headers)
    assert resp.status_code == 200
    assert len(resp.json()) >= 1

    # Update
    resp = client.patch(f"/api/templates/{tpl['id']}", json={
        "name": "Updated Name",
    }, headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["name"] == "Updated Name"

    # Delete
    resp = client.delete(f"/api/templates/{tpl['id']}", headers=auth_headers)
    assert resp.status_code == 204


def test_template_isolation(client, auth_headers):
    """User can only see their own templates."""
    resp = client.post("/api/templates", json={
        "name": "Private Template",
        "body": "Private content",
    }, headers=auth_headers)
    assert resp.status_code == 201
    tpl_id = resp.json()["id"]

    # Create second user
    resp2 = client.post("/api/auth/register", json={
        "email": "other@test.com", "password": "password123", "name": "Other",
    })
    assert resp2.status_code == 201
    other_token = resp2.json()["access_token"]
    other_headers = {"Authorization": f"Bearer {other_token}"}

    # Other user should NOT see first user's template
    resp3 = client.get("/api/templates", headers=other_headers)
    assert all(t["id"] != tpl_id for t in resp3.json())


# ---- Contacts ----
def test_create_and_list_contact(client, auth_headers):
    resp = client.post("/api/contacts", json={
        "email": "john@example.com",
        "name": "John Doe",
        "company": "Acme Inc",
    }, headers=auth_headers)
    assert resp.status_code == 201
    contact = resp.json()
    assert contact["email"] == "john@example.com"

    # Search by name
    resp = client.get("/api/contacts?q=John", headers=auth_headers)
    assert resp.status_code == 200
    assert len(resp.json()) >= 1

    # Search by email
    resp = client.get("/api/contacts?q=example.com", headers=auth_headers)
    assert len(resp.json()) >= 1


def test_contact_update_and_delete(client, auth_headers):
    resp = client.post("/api/contacts", json={
        "email": "jane@test.com",
        "name": "Jane",
    }, headers=auth_headers)
    cid = resp.json()["id"]

    resp = client.patch(f"/api/contacts/{cid}", json={"company": "NewCo"}, headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["company"] == "NewCo"

    resp = client.delete(f"/api/contacts/{cid}", headers=auth_headers)
    assert resp.status_code == 204


# ---- Snooze / Archive ----
def test_snooze_and_unsnooze(client, auth_headers, test_user):
    user, _ = test_user
    # Create an email
    resp = client.post("/api/emails", json={
        "sender": "boss@example.com",
        "subject": "Urgent meeting",
        "body": "We need to talk.",
    }, headers=auth_headers)
    assert resp.status_code == 201
    eid = resp.json()["id"]

    # Snooze
    resp = client.post(f"/api/emails/{eid}/snooze", json={"hours": 4}, headers=auth_headers)
    assert resp.status_code == 200

    # Verify it's snoozed (should not appear in default list)
    resp = client.get("/api/emails", headers=auth_headers)
    assert all(e["id"] != eid for e in resp.json()["items"])

    # But appears with show_snoozed
    resp = client.get("/api/emails?show_snoozed=true", headers=auth_headers)
    assert any(e["id"] == eid for e in resp.json()["items"])

    # Unsnooze
    resp = client.post(f"/api/emails/{eid}/unsnooze", headers=auth_headers)
    assert resp.status_code == 200

    # Now it should appear
    resp = client.get("/api/emails", headers=auth_headers)
    assert any(e["id"] == eid for e in resp.json()["items"])


def test_archive_and_unarchive(client, auth_headers):
    resp = client.post("/api/emails", json={
        "sender": "promo@example.com",
        "subject": "Sale!",
        "body": "Big sale this weekend.",
    }, headers=auth_headers)
    eid = resp.json()["id"]

    # Archive
    resp = client.post(f"/api/emails/{eid}/archive", headers=auth_headers)
    assert resp.status_code == 200

    # Should not appear by default
    resp = client.get("/api/emails", headers=auth_headers)
    assert all(e["id"] != eid for e in resp.json()["items"])

    # Should appear with include_archived
    resp = client.get("/api/emails?include_archived=true", headers=auth_headers)
    assert any(e["id"] == eid for e in resp.json()["items"])

    # Unarchive
    resp = client.post(f"/api/emails/{eid}/unarchive", headers=auth_headers)
    assert resp.status_code == 200
    resp = client.get("/api/emails", headers=auth_headers)
    assert any(e["id"] == eid for e in resp.json()["items"])


# ---- Bulk Actions ----
def test_bulk_archive(client, auth_headers):
    ids = []
    for i in range(3):
        resp = client.post("/api/emails", json={
            "sender": f"bulk{i}@example.com",
            "subject": f"Bulk {i}",
            "body": f"Body {i}",
        }, headers=auth_headers)
        ids.append(resp.json()["id"])

    resp = client.post("/api/emails/bulk", json={
        "email_ids": ids,
        "action": "archive",
    }, headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["affected"] == 3


def test_bulk_categorize(client, auth_headers):
    ids = []
    for i in range(2):
        resp = client.post("/api/emails", json={
            "sender": f"cat{i}@example.com",
            "subject": f"Cat {i}",
            "body": f"Body {i}",
        }, headers=auth_headers)
        ids.append(resp.json()["id"])

    resp = client.post("/api/emails/bulk", json={
        "email_ids": ids,
        "action": "categorize",
        "value": "billing",
    }, headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["affected"] == 2


# ---- Notifications ----
def test_notification_lifecycle(client, auth_headers):
    # Initially no notifications
    resp = client.get("/api/notifications", headers=auth_headers)
    assert resp.status_code == 200
    assert len(resp.json()) == 0

    resp = client.get("/api/notifications/count", headers=auth_headers)
    assert resp.json()["unread"] == 0

    # Create notification directly via service
    from app.services import notification_service
    from app.database import SessionLocal
    db = SessionLocal()
    try:
        notif = notification_service.create_notification(
            db, 1, type="test", title="Test Notif", message="Hello",
        )
        notif_id = notif.id
    finally:
        db.close()

    # List
    resp = client.get("/api/notifications", headers=auth_headers)
    assert len(resp.json()) >= 1

    # Count
    resp = client.get("/api/notifications/count", headers=auth_headers)
    assert resp.json()["unread"] >= 1

    # Mark read
    resp = client.post(f"/api/notifications/{notif_id}/read", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["is_read"] == True


# ---- Automation Rules ----
def test_automation_rule_crud(client, auth_headers):
    resp = client.post("/api/automation", json={
        "name": "Billing filter",
        "conditions": {
            "logic": "and",
            "rules": [{"field": "sender", "operator": "contains", "value": "billing@"}],
        },
        "actions": {
            "actions": [{"type": "set_category", "value": "billing"}],
        },
    }, headers=auth_headers)
    assert resp.status_code == 201
    rule = resp.json()
    rid = rule["id"]

    # List
    resp = client.get("/api/automation", headers=auth_headers)
    assert len(resp.json()) >= 1

    # Update
    resp = client.patch(f"/api/automation/{rid}", json={"is_active": False}, headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["is_active"] == False

    # Delete
    resp = client.delete(f"/api/automation/{rid}", headers=auth_headers)
    assert resp.status_code == 204


# ---- Mail Accounts ----
def test_mail_account_crud(client, auth_headers):
    resp = client.post("/api/mail-accounts", json={
        "email_address": "test@mail.com",
        "imap_host": "imap.mail.com",
        "imap_port": 993,
        "imap_password": "secret",
    }, headers=auth_headers)
    assert resp.status_code == 201
    aid = resp.json()["id"]

    resp = client.get("/api/mail-accounts", headers=auth_headers)
    assert len(resp.json()) >= 1

    resp = client.delete(f"/api/mail-accounts/{aid}", headers=auth_headers)
    assert resp.status_code == 204


# ---- Webhooks ----
def test_webhook_crud(client, auth_headers):
    resp = client.post("/api/webhooks", json={
        "url": "https://hooks.slack.com/test",
        "events": ["new_email", "followup_overdue"],
    }, headers=auth_headers)
    assert resp.status_code == 201
    wid = resp.json()["id"]

    resp = client.get("/api/webhooks", headers=auth_headers)
    assert len(resp.json()) >= 1

    resp = client.delete(f"/api/webhooks/{wid}", headers=auth_headers)
    assert resp.status_code == 204


# ---- Email Notes ----
def test_email_notes(client, auth_headers):
    # Create email
    resp = client.post("/api/emails", json={
        "sender": "note@example.com",
        "subject": "Note test",
        "body": "Test body",
    }, headers=auth_headers)
    eid = resp.json()["id"]

    # Add note
    resp = client.post(f"/api/emails/{eid}/notes", json={
        "body": "This is an internal note",
    }, headers=auth_headers)
    assert resp.status_code == 201
    nid = resp.json()["id"]
    assert resp.json()["body"] == "This is an internal note"

    # List notes
    resp = client.get(f"/api/emails/{eid}/notes", headers=auth_headers)
    assert len(resp.json()) >= 1

    # Delete note
    resp = client.delete(f"/api/emails/{eid}/notes/{nid}", headers=auth_headers)
    assert resp.status_code == 204


# ---- Sentiment ----
def test_sentiment_rule_based(fresh_db):
    """Test the rule-based sentiment fallback."""
    from app.ai.categorizer import _categorize_with_rules
    cat, urg, ents, sentiment = _categorize_with_rules(
        "Complaint about service",
        "This is absolutely unacceptable! I am furious about the terrible service.",
    )
    assert sentiment == "angry"

    cat2, urg2, ents2, sentiment2 = _categorize_with_rules(
        "Thank you",
        "Thank you so much for the great work! Very impressed.",
    )
    assert sentiment2 == "positive"


# ---- Reply Scheduling ----
def test_schedule_reply(client, auth_headers, fresh_db, test_user):
    user, _ = test_user
    from app.services import email_service
    from datetime import datetime, timedelta

    email = email_service.create_email(fresh_db, {
        "sender": "sched@example.com",
        "subject": "Schedule test",
        "body": "Test",
        "user_id": user.id,
    })
    # Generate replies
    from app.models import Reply
    from app.database import SessionLocal
    db = SessionLocal()
    try:
        reply = Reply(email_id=email.id, body="Scheduled reply", tone="professional")
        db.add(reply)
        db.commit()
        db.refresh(reply)
        reply_id = reply.id
    finally:
        db.close()

    # Schedule it
    future = (datetime.utcnow() + timedelta(hours=2)).isoformat()
    resp = client.post(f"/api/replies/{reply_id}/schedule", json={
        "scheduled_at": future,
    }, headers=auth_headers)
    assert resp.status_code == 200
