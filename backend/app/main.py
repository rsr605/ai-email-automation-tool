"""FastAPI application entrypoint."""
from __future__ import annotations

import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.dependencies import get_current_user
from app.bootstrap import seed_categories
from app.config import settings
from app.database import Base, SessionLocal, engine
from app.routers import (
    analytics, auth, automation, categories, chat, contacts, emails, follow_ups,
    imap, mail_accounts, notifications, replies, search, sequences, settings as settings_router,
    snippets, templates, tracking, webhooks,
)
from app.scheduler import start_scheduler
from app.services import auth_service, demo_seeder, followup_service

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger("app")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup: create tables, seed categories, optionally seed demo inbox, start scheduler."""
    logger.info("Starting AI Email Automation backend")
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        seed_categories(db)
        # Ensure demo user exists
        demo_user = auth_service.get_or_create_demo_user(db)
        if settings.demo_seed_on_start:
            demo_seeder.seed_demo_inbox(db, user_id=demo_user.id)
        # Process any follow-ups overdue at startup
        followup_service.process_overdue(db)
    finally:
        db.close()

    start_scheduler()
    yield
    logger.info("Shutting down")


app = FastAPI(
    title="AI Email Automation Tool",
    description="Automated email categorization, AI reply suggestions, follow-up tracker, analytics.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "ai-email-automation", "llm_enabled": settings.llm_enabled}


@app.post("/api/seed/demo")
def seed_demo_route(current_user=Depends(get_current_user)):
    from app.database import SessionLocal
    db = SessionLocal()
    try:
        count = demo_seeder.seed_demo_inbox(db, user_id=current_user.id)
        return {"message": f"Seeded {count} demo email(s)", "count": count}
    finally:
        db.close()


# Register API routers
for r in (
    analytics, auth, automation, categories, chat, contacts, emails, follow_ups,
    imap, mail_accounts, notifications, replies, search, sequences, settings_router,
    snippets, templates, tracking, webhooks,
):
    app.include_router(r.router)


# Serve built frontend (if present) at root.
_FRONTEND_DIST = Path("/workspace/frontend/dist")
if _FRONTEND_DIST.is_dir() and (_FRONTEND_DIST / "index.html").exists():
    app.mount("/", StaticFiles(directory=str(_FRONTEND_DIST), html=True), name="frontend")
    logger.info("Serving frontend from %s", _FRONTEND_DIST)
else:
    logger.info("Frontend build not found at %s; API-only mode", _FRONTEND_DIST)

    @app.get("/")
    def root():
        return {
            "service": "AI Email Automation Tool",
            "message": "Backend running. Frontend not yet built.",
            "docs": "/docs",
        }
