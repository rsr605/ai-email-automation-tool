"""Tests for user settings and connection status."""
from __future__ import annotations


def test_get_settings(client, auth_headers):
    """GET /api/settings returns user preferences."""
    resp = client.get("/api/settings", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "default_tone" in data
    assert "auto_analyze" in data
    assert data["default_tone"] == "professional"
    assert data["auto_analyze"] is False


def test_update_settings(client, auth_headers):
    """PATCH /api/settings updates user preferences."""
    resp = client.patch("/api/settings", headers=auth_headers, json={
        "default_tone": "friendly",
        "auto_analyze": True,
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["default_tone"] == "friendly"
    assert data["auto_analyze"] is True

    # Verify persistence
    resp2 = client.get("/api/settings", headers=auth_headers)
    assert resp2.json()["default_tone"] == "friendly"


def test_get_connections(client, auth_headers):
    """GET /api/settings/connections returns connection statuses."""
    resp = client.get("/api/settings/connections", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "imap" in data
    assert "smtp" in data
    assert "ai" in data
    assert "enabled" in data["imap"]
    assert "enabled" in data["smtp"]
    assert "enabled" in data["ai"]


def test_settings_require_auth(client):
    """Settings endpoints require authentication."""
    assert client.get("/api/settings").status_code == 401
    assert client.patch("/api/settings", json={"default_tone": "concise"}).status_code == 401
    assert client.get("/api/settings/connections").status_code == 401
