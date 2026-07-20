# Task: AI Email Automation Tool — End-to-End Build & Test

## Goal
Build a full-stack AI email automation tool with categorization, reply suggestions,
follow-up tracking, and analytics. Verify with unit tests, integration tests, and
browser tests.

## Acceptance Criteria (checkboxes)

### Backend
- [x] FastAPI app boots and serves `/api/health` → `{status: ok}`
- [x] DB schema migrated via Alembic (categories, emails, replies, follow_ups, metrics_snapshots)
- [x] Categories seeded (8: work, personal, billing, support, marketing, social, security, other)
- [x] Demo inbox seeder creates 12 realistic emails on first boot
- [x] `POST /api/emails/{id}/analyze` categorizes (type + urgency), extracts entities, generates ≥1 reply, schedules follow-up
- [x] Rule-based categorization fallback works when AI unavailable
- [x] `POST /api/replies/{id}/send` marks reply sent, updates email status → responded, cancels pending follow-ups, records responded_at
- [x] `GET /api/follow-ups` lists active follow-ups; PATCH updates status
- [x] `GET /api/analytics` returns response times (avg/median/p90), resolution rate, category/urgency breakdowns, volume + response time trends
- [x] IMAP connector present and disabled without creds (graceful)

### Frontend
- [x] Inbox page with filters (search, category, urgency, status) + pagination
- [x] Email detail with body, category/urgency badges, reply suggestions, follow-ups
- [x] Follow-ups page with status filters + mark done/cancel
- [x] Analytics dashboard with stat cards + 4 charts (volume trend, response time trend, category bar, urgency pie)

### Infrastructure
- [x] Background service runs uvicorn (production) on port 8000
- [x] Caddy reverse_proxy at / → port 8000
- [x] All env keys via backend (no hardcoded creds/URLs)
- [x] Preview URL reachable (HTTP 200)

### Tests
- [ ] Unit tests: categorizer rules, reply engine templates, analytics percentile math, follow-up scheduling
- [ ] Integration tests: create email → analyze → send reply → verify status + analytics reflect it
- [ ] Browser tests: inbox loads, filters work, email detail shows replies, follow-ups page works, analytics renders charts

## Files touched
- `/workspace/backend/app/**` (config, models, schemas, ai, services, routers, scheduler, main, bootstrap)
- `/workspace/backend/alembic/**` (migrations)
- `/workspace/frontend/src/**` (App, main, pages, components, api)
- `/workspace/backend/tests/**` (unit + integration)

## Test strategy
- Unit: pure-Python functions (categorizer rules, reply templates, percentile math).
- Integration: FastAPI TestClient against a throwaway in-memory SQLite DB.
- Browser: delegated to tester sub-agent against the preview URL.
