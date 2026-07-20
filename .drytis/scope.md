# Scope

## In Scope
- Full email categorization (type + urgency) with AI + rule-based fallback
- AI-powered reply suggestions with tone control
- Follow-up tracker with auto-detection + reminder scheduling + statuses
- Response analytics dashboard (response time, resolution, volume, distribution)
- Inbox view with filters (category, urgency, status, search)
- Email detail view with replies + follow-up status
- Demo inbox seeder (10+ realistic emails across categories) for instant usability
- IMAP fetch connector (real, optional — disabled without creds)
- REST API (FastAPI)
- React/Vite/Tailwind frontend (Inbox, Detail, Follow-ups, Analytics)
- Background scheduler (follow-up checker + optional IMAP poll)
- Unit + integration tests
- Production deployment

## Out of Scope (for this build)
- Real SMTP sending (replies "sent" = marked as sent in DB; no actual email delivery)
- OAuth/Gmail API (using IMAP basics; OAuth out of scope)
- Multi-user / per-user inboxes (single shared mailbox model)
- Attachments processing
- Calendar integration
- Mobile app
- Real-time websockets (refresh-based UI)
- Pre-computed metrics rollups (live computation sufficient at this scale)
- Per-user auth (single-tenant demo tool)

## Phases (ordered)
1. Backend scaffold + config + env
2. DB models + Alembic migrations
3. AI layer (categorizer + reply engine)
4. IMAP connector + demo inbox seeder
5. API routers (emails, replies, follow-ups, analytics)
6. Frontend scaffold + pages
7. Background service + scheduler
8. Unit + integration tests
9. Full verification (infra + reviewer + tester)
