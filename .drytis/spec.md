# AI Email Automation Tool — Spec

## Overview
Full-stack tool that automatically categorizes incoming emails by type and urgency,
generates AI-suggested replies, manages follow-up reminders, and tracks response metrics.

## Tech Stack
- **Backend**: Python 3, FastAPI, SQLAlchemy 2.x (sync), Alembic migrations, Pydantic v2
- **AI**: OpenAI-compatible LLM gateway (categorizer + reply engine)
- **Mail**: IMAP integration + demo inbox seeder (works out-of-the-box without a mailbox)
- **Frontend**: React + Vite + TailwindCSS + Recharts
- **DB**: MySQL (auto-provisioned)

## Key Decisions
- AI is **optional & graceful**: rule-based fallback if no LLM key / API error.
- Demo inbox seeder seeds realistic emails on first run so the tool is usable instantly.
- IMAP connector is real but disabled by default (no creds) — can be enabled via env.
- Backend serves as both API server and (built) frontend static host via Caddy reverse-proxy.
- Production backend: `uvicorn app.main:app --host 0.0.0.0 --port 8000` (FastAPI/Starlette).
- Frontend built (`npm run build`) and served by backend `/` static route in prod; dev Vite optional.

## Modules
1. **Email Categorizer** — type (work/personal/billing/support/marketing/social/security/other)
   + urgency (low/normal/high/urgent) + entity extraction; rule-based fallback.
2. **Reply Suggestion Engine** — 1–3 context-aware drafts with tone control (professional/friendly/concise).
3. **Follow-up Tracker** — auto-detects unanswered emails needing replies; statuses pending/sent/done/overdue.
4. **Response Analytics** — response time (avg/p50/p90), resolution rate per category, volume trends, distributions.

## Privacy & Compliance
- No email content is persisted to external services beyond the configured LLM gateway (configurable off).
- IMAP creds, LLM key stored only in backend env (never hardcoded, never logged).
- PII handling minimized: sender email stored; bodies retained per `EMAIL_RETENTION_DAYS` setting.
- All AI calls logged with email id + token usage (not body) for audit.

## Phases
1. Backend scaffold + config + env
2. DB models + Alembic migrations
3. AI layer (categorizer + reply engine)
4. IMAP connector + demo inbox seeder
5. API routers (emails, replies, follow-ups, analytics)
6. Frontend scaffold + pages
7. Background service + scheduler
8. Unit + integration tests
9. Full verification
