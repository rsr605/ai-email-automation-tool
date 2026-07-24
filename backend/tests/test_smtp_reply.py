"""Tests for SMTP reply sending and graceful fallback."""
from __future__ import annotations

from unittest.mock import patch


def test_send_reply_marked_when_smtp_unconfigured(client, fresh_db, auth_headers):
    """When SMTP is not configured, reply is marked as sent (not delivered via SMTP)."""
    # Create an email + analyze it to generate replies
    resp = client.post("/api/emails", headers=auth_headers, json={
        "sender": "boss@company.com",
        "subject": "Need status report",
        "body": "Please send the weekly status report by EOD.",
    })
    assert resp.status_code == 201
    email_id = resp.json()["id"]

    # Analyze to generate reply drafts
    resp = client.post(f"/api/emails/{email_id}/analyze", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["replies_created"] >= 1

    # Get the reply id
    resp = client.get(f"/api/replies?email_id={email_id}", headers=auth_headers)
    replies = resp.json()
    assert len(replies) >= 1
    reply_id = replies[0]["id"]

    # Send the reply
    resp = client.post(f"/api/replies/{reply_id}/send", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["used"] is True
    assert data["sent_at"] is not None
    assert data["email_status"] == "responded"
    assert data["delivered"] is False
    assert data["delivery_method"] == "marked"


def test_send_reply_with_edited_body(client, fresh_db, auth_headers):
    """Sending a reply with an edited body updates the stored body."""
    # Create + analyze
    resp = client.post("/api/emails", headers=auth_headers, json={
        "sender": "client@external.com",
        "subject": "Question about pricing",
        "body": "What are your enterprise rates?",
    })
    email_id = resp.json()["id"]
    client.post(f"/api/emails/{email_id}/analyze", headers=auth_headers)

    resp = client.get(f"/api/replies?email_id={email_id}", headers=auth_headers)
    reply_id = resp.json()[0]["id"]

    edited = "This is my custom edited reply body."
    resp = client.post(f"/api/replies/{reply_id}/send", headers=auth_headers, json={"body": edited})
    assert resp.status_code == 200

    # Verify the body was updated
    resp = client.get(f"/api/replies?email_id={email_id}", headers=auth_headers)
    sent_reply = [r for r in resp.json() if r["id"] == reply_id][0]
    assert sent_reply["body"] == edited


def test_send_reply_smtp_success(client, fresh_db, auth_headers):
    """When SMTP is configured and succeeds, reply is delivered."""
    with patch("app.services.reply_service.smtp_send", return_value=True) as mock_send:
        resp = client.post("/api/emails", headers=auth_headers, json={
            "sender": "recipient@external.com",
            "subject": "Test",
            "body": "Test body",
        })
        email_id = resp.json()["id"]
        client.post(f"/api/emails/{email_id}/analyze", headers=auth_headers)

        resp = client.get(f"/api/replies?email_id={email_id}", headers=auth_headers)
        reply_id = resp.json()[0]["id"]

        resp = client.post(f"/api/replies/{reply_id}/send", headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert data["delivered"] is True
        assert data["delivery_method"] == "smtp"
        mock_send.assert_called_once()


def test_send_reply_smtp_failure_graceful(client, fresh_db, auth_headers):
    """When SMTP fails, reply is still marked as sent (graceful degradation)."""
    with patch("app.services.smtp_client.smtp_enabled", return_value=True), \
         patch("app.services.smtp_client.send_email", return_value=False):
        resp = client.post("/api/emails", headers=auth_headers, json={
            "sender": "another@external.com",
            "subject": "Another test",
            "body": "Another body",
        })
        email_id = resp.json()["id"]
        client.post(f"/api/emails/{email_id}/analyze", headers=auth_headers)

        resp = client.get(f"/api/replies?email_id={email_id}", headers=auth_headers)
        reply_id = resp.json()[0]["id"]

        resp = client.post(f"/api/replies/{reply_id}/send", headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert data["delivered"] is False
        assert data["delivery_method"] == "marked"
        assert data["used"] is True  # still marked as used/sent
