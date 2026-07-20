# Architecture

## Directory Structure
```
/workspace
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                 # FastAPI app + static serving + lifespan
│   │   ├── config.py               # Pydantic settings from env
│   │   ├── database.py             # SQLAlchemy engine + session
│   │   ├── models.py               # ORM models
│   │   ├── schemas.py              # Pydantic schemas
│   │   ├── ai/
│   │   │   ├── __init__.py
│   │   │   ├── client.py           # OpenAI-compatible client wrapper
│   │   │   ├── categorizer.py      # Email categorization (AI + rule fallback)
│   │   │   └── reply_engine.py     # Reply draft generation
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── email_service.py    # email CRUD + analyze orchestration
│   │   │   ├── imap_client.py      # IMAP fetch (optional)
│   │   │   ├── demo_seeder.py      # demo inbox seeding
│   │   │   ├── followup_service.py # follow-up detection/scheduling
│   │   │   └── analytics_service.py# metrics computation
│   │   ├── routers/
│   │   │   ├── __init__.py
│   │   │   ├── emails.py
│   │   │   ├── replies.py
│   │   │   ├── follow_ups.py
│   │   │   ├── analytics.py
│   │   │   └── imap.py
│   │   └── scheduler.py            # periodic fetch + followup checker
│   ├── alembic/                    # migrations
│   ├── tests/
│   ├── alembic.ini
│   ├── requirements.txt
│   └── pytest.ini
├── frontend/
│   ├── src/
│   │   ├── main.jsx
│   │   ├── App.jsx
│   │   ├── api.js
│   │   ├── components/
│   │   └── pages/
│   │       ├── Inbox.jsx
│   │       ├── EmailDetail.jsx
│   │       ├── FollowUps.jsx
│   │       └── Analytics.jsx
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   └── tailwind.config.js
├── .drytis/
└── setup script (managed)
```

## Data Flow
1. **Ingest**: IMAP fetch OR demo seeder OR POST /api/emails → row in `emails` (status=pending).
2. **Analyze**: POST /api/emails/{id}/analyze → categorizer assigns category+urgency → reply engine
   generates drafts → reply rows created → follow-up auto-scheduled if reply likely needed.
3. **Send reply**: POST /api/replies/{id}/send → marks reply used+sent, email status=responded,
   cancels pending follow-ups, records response_time.
4. **Follow-ups**: scheduler scans pending follow-ups whose due_at < now → status=overdue.
5. **Analytics**: real-time computation from emails+replies (no precomputed rollups needed at this scale).

## Routing (Caddy)
- `/api/*` → reverse_proxy to backend (port 8000)
- `/` (root) → backend serves built frontend static from `frontend/dist`
- Single backend service handles both; Caddy just forwards to port 8000.

## Background Services
- `backend` (uvicorn) — main API + static host; port 8000.
- `scheduler` — periodic: every 5min run follow-up checker + (if IMAP enabled) email fetch.
  Implemented as in-process asyncio task within the FastAPI app (no separate process needed).

## Ports
- Backend: 8000 (uvicorn)
- Frontend dev (optional, ad-hoc only): 5173 (vite) — not registered as bg service.
