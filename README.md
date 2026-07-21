<details>
<summary><strong>📋 Table of Contents</strong></summary>

- [Overview](#overview)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Architecture](#architecture)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Environment Variables](#environment-variables)
- [API Reference](#api-reference)
- [Database Schema](#database-schema)
- [Testing](#testing)
- [Deployment](#deployment)
- [Contributing](#contributing)
- [License](#license)
- [Author](#-author)

</details>

# AI Email Automation Tool

## Overview

Full-stack application that automatically categorizes incoming emails by type and urgency, generates AI-suggested replies, manages follow-up reminders, and tracks response metrics — all from a clean, modern dashboard.

The system uses an OpenAI-compatible LLM to understand email content, classify it, and draft context-aware responses. A built-in demo inbox seeder lets you explore all features immediately without connecting a real mailbox.

### How It Works

1. **Ingestion** — Emails arrive via IMAP fetch or the demo seeder
2. **Analysis** — The AI categorizer assigns a type (work, billing, support, etc.) and urgency level (low → urgent)
3. **Reply Generation** — The reply engine drafts 1–3 response options in your chosen tone
4. **Follow-up** — Unanswered emails are automatically flagged for follow-up after a configurable delay
5. **Analytics** — Response times, resolution rates, and volume trends are tracked on the dashboard

---

## Features

### 📨 Email Categorization
- Classifies by **type**: work, personal, billing, support, marketing, social, security, other
- Assigns **urgency**: low, normal, high, urgent
- Extracts key entities (dates, amounts, contact info)
- Rule-based fallback when AI is unavailable

### 💬 AI Reply Suggestions
- Context-aware reply drafts for any email
- Tone control: professional, friendly, or concise
- Editable before sending; tracks which suggestions were used

### 🔔 Follow-up Tracker
- Auto-detects emails needing a reply that haven't been answered
- Configurable reminder delay (default: 48 hours)
- Status tracking: pending → sent → done / overdue

### 📊 Response Analytics
- Response time metrics: average, p50, p90
- Resolution rate per category
- Email volume trends over time
- Category & urgency distribution

### 🔍 Full-text Search
- Search across email subjects, bodies, and senders
- Natural-language query parsing (e.g. `"urgent billing last week"`)

---

## Tech Stack

| Layer        | Technology |
|--------------|------------|
| **Backend**  | Python 3 · FastAPI · SQLAlchemy 2.0 · Alembic · Pydantic v2 |
| **AI**       | OpenAI-compatible LLM (categorizer + reply engine) |
| **Mail**     | IMAP integration + built-in demo inbox seeder |
| **Frontend** | React 19 · Vite · TailwindCSS · Recharts |
| **Database** | MySQL 8 |
| **Server**   | Uvicorn (production) |
| **Testing**  | Pytest · Pytest-asyncio |

---

## Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                         Browser (React SPA)                   │
│  Inbox  ·  Email Detail  ·  Follow-ups  ·  Analytics         │
└──────────────────────────┬───────────────────────────────────┘
                           │ HTTP /api/*
┌──────────────────────────▼───────────────────────────────────┐
│                     Caddy (Reverse Proxy)                     │
└──────────────────────────┬───────────────────────────────────┘
                           │
┌──────────────────────────▼───────────────────────────────────┐
│                    FastAPI Application                        │
│                                                               │
│  ┌──────────┐  ┌──────────┐  ┌───────────┐  ┌────────────┐  │
│  │ Routers  │→ │ Services │→ │    AI     │  │  Scheduler │  │
│  │ (API)    │  │(Business)│  │  Layer    │  │ (Follow-ups)│  │
│  └──────────┘  └──────────┘  └─────┬─────┘  └────────────┘  │
│                                   │                           │
│                              ┌────▼─────┐                     │
│                              │  OpenAI  │                     │
│                              │   LLM    │                     │
│                              └──────────┘                     │
└──────────────────────────┬───────────────────────────────────┘
                           │
                    ┌──────▼──────┐         ┌──────────────┐
                    │   MySQL 8   │         │  IMAP Server │
                    │ (5 tables)  │         │  (optional)  │
                    └─────────────┘         └──────────────┘
```

---

## Project Structure

```
.
├── backend/
│   ├── app/
│   │   ├── ai/                  # LLM client, categorizer, reply engine
│   │   │   ├── client.py        #   OpenAI-compatible wrapper
│   │   │   ├── categorizer.py   #   Email classification logic
│   │   │   ├── reply_engine.py  #   Reply draft generation
│   │   │   └── search_parser.py #   Natural-language search parser
│   │   ├── routers/             # API route handlers
│   │   │   ├── analytics.py
│   │   │   ├── categories.py
│   │   │   ├── emails.py
│   │   │   ├── follow_ups.py
│   │   │   ├── imap.py
│   │   │   ├── replies.py
│   │   │   └── search.py
│   │   ├── services/            # Business logic layer
│   │   │   ├── analytics_service.py
│   │   │   ├── demo_seeder.py
│   │   │   ├── email_service.py
│   │   │   ├── followup_service.py
│   │   │   ├── imap_client.py
│   │   │   └── reply_service.py
│   │   ├── config.py            # Pydantic settings
│   │   ├── database.py          # SQLAlchemy engine + session
│   │   ├── main.py              # FastAPI app entry point
│   │   ├── models.py            # ORM models
│   │   ├── schemas.py           # Pydantic request/response schemas
│   │   ├── scheduler.py         # Background task scheduler
│   │   └── bootstrap.py         # Startup logic (seeding, etc.)
│   ├── alembic/                 # Database migrations
│   │   └── versions/
│   ├── tests/                   # Pytest test suite
│   │   ├── conftest.py
│   │   ├── test_api_integration.py
│   │   ├── test_categorizer.py
│   │   ├── topic_engine.py
│   │   ├── test_search_parser.py
│   │   ├── test_analytics_math.py
│   │   └── test_followup_service.py
│   ├── requirements.txt
│   └── alembic.ini
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   │   ├── Inbox.jsx
│   │   │   ├── EmailDetail.jsx
│   │   │   ├── FollowUps.jsx
│   │   │   └回 Analytics.jsx
│   │   ├── components/
│   │   ├── App.jsx
│   stray chars
│   │   ├── api.js
│   │   └── main.jsx
│   └── package.json
├── README.md
├── CONTRIBUTING.md
    LICENSE
└── .gitignore
```

---

## Getting Started

### Prerequisites

| Requirement | Version |
|-------------|---------|
| Python | 3.10+ |
| Node.js | 18+ |
| MySQL | 8.0+ |

### Backend Setup

```bash
cd backend

# Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env             # then edit with your settings

# Create the database
mysql -u root -p -e "CREATE DATABASE ai_email_automation CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"

# Run database migrations
alembic upgrade head

# Start the API server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000` with interactive Swagger docs at `http(`< /docs`).

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start the development server
npm run dev

# Or build for production
npm run build
```

The frontend dev server runs at `http://localhost:5173`.

> **Tip:** The frontend calls the backend API at `http://localhost:8000` by default. Update the API base URL in `src/api.js` if your backend runs elsewhere.

---

## Environment Variables

All configuration is done via a `.env` file in `backend/`. Copy `.env.example` to get started:

```bash
cp backend/.env.example backend/.env
```

| Variable | Description | Required | Default |
|----------|-------------|:--------:|---------|
| `DATABASE_URL` | SQLAlchemy MySQL connection string | ✅ | — |
| `OPENAI_API_KEY` | OpenAI-compatible LLM API key | ✅* | — |
| `OPENAI_BASE_URL` | LLM gateway base URL | ✅* | — |
| `LLM_MODEL` | Chat model name | — | `gpt-4o-mini` |
| `LLM_ENABLED` | Master switch for AI features | — | `true` |
| `IMAP_HOST` | IMAP server host (empty = disabled) | — | — |
| `UL_PORT` | IMAP server port | — | `993` |
| `IMAP_USER` | IMAP username | — | — |
| `IMAP_PASSWORD` | IMAP password | — | — |
| `IMAP_SSL` | Use SSL for IMAP connection | — | `true` |
| `DEMO_SEED_ON_START` | Seed demo inbox on first boot | — | `true` |
| `FOLLOWUP_DELAY_HOURS` | Hours before follow-up flag | — | `48` |
| `EMAIL_RETENTION_DAYS` | Days to retain emails | — | `90` |
| `CORS_ORIGINS` | Allowed CORS origins | — | `*` |

> *\*If you set `LLM_ENABLED=false`, AI keys are not required — the app falls back to rule-based heuristics for categorization and templated replies.*

> **No IMAP mailbox?** No problem. With `DEMO_SEED_ON_START=true`, the app seeds a realistic demo inbox on startup so you can explore every feature immediately.

---

## API Reference

All endpoints are prefixed with `/api`. Full interactive documentation is available at `/docs` (Swagger UI) when the server is running.

### Emails

| Method | Endpoint | Description |
|:------:|----------|-------------|
| `GET` | `/api/emails` | List emails — supports filtering by `category`, `urgency`, `status` |
| `POST` | `/api/emails` | Ingest a new email manually |
| `POST` | `/api/emails/{id}/analyze` | Run AI categorization + generate reply suggestions |
| `GET` | `/api/email/{id}` | Get a single email with its replies and follow-ups |
| `PATCH` | `/api/emails/{id}` | Update email status (e.g. mark as responded) |

**Example — list urgent billing emails:**
```
GET /api/emails?category=billing&urgency=urgent
```

### Replies

| Method | Endpoint | Description |
|:------:|----------|-------------|
| `GET` | `/api/replies` | List reply suggestions |
| `POST` | `/api/replies/{id}/send` | Mark a reply as sent / used |

### Follow-ups

| Method | Endpoint | Description |
|:------:|----------|-------------|
| `GET` | `/api/follow-ups` | List follow-up reminders (filter by `status`) |
| `POST` | `/api/follow-ups` | Create a follow-up reminder |
| `PATCH` | `/api/follow-ups/{id}` | Update status (pending → sent → done) |

### Analytics

| Method | Endpoint | Description |
|:------:|----------|-------------|
| `GET` | `/api/analytics` | Dashboard metrics — response times, resolution rates, volume trends |

### Other

| Method | Endpoint | Description |
|:------:|----------|-------------|
| `GET` | `/api/categories` | List all category definitions |
| `GET` | `/api/search?q=...` | Full-text search across emails |
| `POST` | `/api/imap/fetch` | Trigger a manual IMAP pull |

---

## Database Schema

Five core tables. Schema changes are managed exclusively through Alembic migrations.

```
categories                 emails                    replies
┌────────────────┐         ┌─────────────────────┐    ┌────────────────────┐
│ id          PK │◄──┐     │ id               PK │    │ id              PK │
│ name        UQ │   │     │ message_id          │    │ email_id        FK │──► emails.id
│ label          │   └─────│ category_id       FK │    │ draft_text         │
│ description    │         │ sender               │    │ final_text         │
└────────────────┘         │ recipient            │    │ tone               │
                           │ subject              │    │ used               │
                           │ body                 │    │ sent_at            │
                           │ urgency              │    └────────────────────┘
                           │ status               │
                           │ entities (JSON)      │    follow_ups
                           │ received_at          │    ┌────────────────────┐
                           │ responded_at         │    │ id              PK │
                           │ ai_used              │    │ email_id        FK │──► emails.id
                           │ created_at           │    │ due_at             │
                           │ updated_at           │    │ status             │
                           └─────────────────────┘    │ notes              │
                                                      └────────────────────┘
                           metrics_snapshots
                           ┌────────────────────┐
                           │ id              PK │
                           │ snapshot_at         │
                           │ metrics (JSON)      │
                           └────────────────────┘
```

**Key relationships:**
- `emails.category_id` → `categories.id` (many-to-one)
- `replies.email_id` → `emails.id` (one-to-many, cascade delete)
- `follow_ups.email_id` → `emails.id` (one-to-many, cascade delete)

---

## Testing

```bash
cd backend
pytest -v
```

Test coverage spans:

| Test File | What It Covers |
|-----------|----------------|
| `test_api_integration.py` | API endpoint integration (list, filter, analyze, replies) |
| `test_categorizer.py` | AI + rule-based categorization logic |
| `test_reply_engine.py` | Reply draft generation, tone control |
| `test_search_parser.py` | Natural-language search query parsing |
| `test_analytics_math.py` | Analytics calculations (p50, p90, resolution rate) |
| `test_followup_service.py` | Follow-up scheduling and status transitions |

---

## Deployment

### Production Architecture

```
Caddy (TLS, reverse proxy)
    │
    ├── / ──► Frontend (static dist/ served by FastAPI)
    └── /api ──► FastAPI (uvicorn, port 8000)
                    │
                    ├── MySQL (persistent volume)
                    └── OpenAI-compatible LLM gateway
```

### Build Steps

**Backend:**
```bash
cd backend
pip install -r requirements.txt
alembic upgrade head
```

**Frontend:**
```bash
cd frontend
npm ci
npm run build          # outputs to dist/
```

The built frontend is served as static files by the FastAPI backend.

### Environment

Set all [environment variables](#environment-variables) in production. Key production settings:
- `LLM_ENABLED=true`
- `DEMO_SEED_ON_START=false` (disable demo data in production)
- `CORS_ORIGINS=https://yourdomain.com`
- Set up real IMAP credentials for live email fetching

---

## Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines on development setup, code style, commit conventions, and pull request workflow.

---

## License

This project is licensed under the MIT License — see [LICENSE](LICENSE).

---

## 👤 Author

This project was developed by **Rohit Singh Rathor**.

[![GitHub](https://img.shields.io/badge/GitHub-rsr605-181717?logo=github)](https://github.com/rsr605)

> *For questions, feedback, or collaboration opportunities, feel free to reach out or open an issue.*
