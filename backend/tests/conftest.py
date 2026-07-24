"""Shared pytest fixtures.

Tests use an isolated file-based SQLite database (NOT the project MySQL),
so they don't pollute real data and run fast anywhere.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

# Make backend/ importable as `app.*` — do this before any app import.
BACKEND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND))


@pytest.fixture(scope="session")
def test_db_path(tmp_path_factory):
    return tmp_path_factory.mktemp("dbs") / "test.db"


@pytest.fixture()
def isolated_settings(monkeypatch, test_db_path):
    """Override settings BEFORE app modules are imported, so engines point at SQLite."""
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{test_db_path}")
    monkeypatch.setenv("LLM_ENABLED", "false")
    monkeypatch.setenv("OPENAI_API_KEY", "")
    monkeypatch.setenv("DEMO_SEED_ON_START", "false")
    monkeypatch.setenv("FOLLOWUP_DELAY_HOURS", "48")
    monkeypatch.setenv("JWT_SECRET", "test-secret-key")
    monkeypatch.setenv("JWT_EXPIRE_HOURS", "1")

    # Purge any previously imported app modules so they re-read the new env.
    for mod in list(sys.modules):
        if mod == "app" or mod.startswith("app."):
            del sys.modules[mod]

    from app import config as cfg
    cfg.get_settings.cache_clear()
    yield
    cfg.get_settings.cache_clear()


@pytest.fixture()
def fresh_db(isolated_settings):
    """Create a fresh schema on the test DB and seed categories. Yields a session."""
    from app.database import Base, SessionLocal, engine
    from app.bootstrap import seed_categories

    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_categories(db)
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def test_user(fresh_db):
    """Create a test user and return (user, token)."""
    from app.services import auth_service

    user = auth_service.create_user(fresh_db, "testuser@test.com", "password123", "Test User")
    token = auth_service.create_access_token({"sub": str(user.id)})
    return user, token


@pytest.fixture()
def auth_headers(test_user):
    """Authorization headers dict for the test user."""
    _, token = test_user
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def client(fresh_db):
    """FastAPI TestClient wired to the test DB with auth overridden to test_user."""
    from fastapi import FastAPI
    from fastapi.testclient import TestClient

    from app.database import get_db
    from app.dependencies import get_current_user
    from app.routers import (
        analytics, auth, automation, categories, contacts, emails, follow_ups,
        imap, mail_accounts, notifications, replies, search, settings as settings_router,
        templates, webhooks,
    )
    from app.main import health

    app = FastAPI(title="test")
    app.add_api_route("/api/health", health, methods=["GET"])
    for r in (
        analytics, auth, automation, categories, contacts, emails, follow_ups,
        imap, mail_accounts, notifications, replies, search, settings_router,
        templates, webhooks,
    ):
        app.include_router(r.router)

    def _override_get_db():
        yield fresh_db

    app.dependency_overrides[get_db] = _override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
