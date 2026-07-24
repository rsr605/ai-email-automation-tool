"""Tests for authentication: register, login, me, isolation."""
from __future__ import annotations


def test_register_success(client):
    """POST /api/auth/register creates a user and returns a JWT."""
    resp = client.post("/api/auth/register", json={
        "email": "newuser@test.com",
        "password": "securepass",
        "name": "New User",
    })
    assert resp.status_code == 201
    data = resp.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert data["user"]["email"] == "newuser@test.com"
    assert data["user"]["name"] == "New User"


def test_register_duplicate_fails(client):
    """Registering with an existing email returns 409."""
    client.post("/api/auth/register", json={
        "email": "dup@test.com", "password": "password1", "name": "Dup",
    })
    resp = client.post("/api/auth/register", json={
        "email": "dup@test.com", "password": "password2", "name": "Dup2",
    })
    assert resp.status_code == 409


def test_login_success(client):
    """POST /api/auth/login with valid credentials returns a JWT."""
    client.post("/api/auth/register", json={
        "email": "login@test.com", "password": "mypassword", "name": "Login User",
    })
    resp = client.post("/api/auth/login", json={
        "email": "login@test.com", "password": "mypassword",
    })
    assert resp.status_code == 200
    data = resp.json()
    assert "access_token" in data
    assert data["user"]["email"] == "login@test.com"


def test_login_wrong_password(client):
    """Login with wrong password returns 401."""
    client.post("/api/auth/register", json={
        "email": "wrong@test.com", "password": "correct", "name": "Wrong",
    })
    resp = client.post("/api/auth/login", json={
        "email": "wrong@test.com", "password": "incorrect",
    })
    assert resp.status_code == 401


def test_me_with_valid_token(client, auth_headers):
    """GET /api/auth/me with valid token returns the user."""
    resp = client.get("/api/auth/me", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["email"] == "testuser@test.com"


def test_me_without_token(client):
    """GET /api/auth/me without token returns 401."""
    resp = client.get("/api/auth/me")
    assert resp.status_code == 401


def test_me_with_invalid_token(client):
    """GET /api/auth/me with garbage token returns 401."""
    resp = client.get("/api/auth/me", headers={"Authorization": "Bearer garbage"})
    assert resp.status_code == 401


def test_protected_endpoint_requires_auth(client):
    """GET /api/emails without token returns 401."""
    resp = client.get("/api/emails")
    assert resp.status_code == 401


def test_user_isolation(client, fresh_db, auth_headers):
    """User A cannot see User B's emails."""
    from app.services import auth_service, email_service

    # Create user B with an email
    user_b = auth_service.create_user(fresh_db, "userb@test.com", "pass123", "User B")
    email_service.create_email(fresh_db, {
        "sender": "someone@external.com",
        "subject": "Private to User B",
        "body": "This should not be visible to User A",
        "user_id": user_b.id,
    })

    # User A (test_user) lists emails — should not see user B's email
    resp = client.get("/api/emails", headers=auth_headers)
    assert resp.status_code == 200
    items = resp.json()["items"]
    assert all("Private to User B" != (i.get("subject") or "") for i in items)
