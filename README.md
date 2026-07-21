# AI Email Automation Tool

Automated email management platform that categorizes incoming emails by type and urgency, generates AI-suggested replies, tracks follow-ups, and provides response analytics — all from a clean, modern dashboard.

![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=white)
![Vite](https://img.shields.io/badge/Vite-7-646CFF?logo=vite&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-8-4479A1?logo=mysql&logoColor=white)
![TailwindCSS](https://img.shields.io/badge/TailwindCSS-4-06B6D4?logo=tailwindcss&logoColor=white)

---

## Features

### 📨 Email Categorization
- Automatically classifies each email by **type**: work, personal, billing, support, marketing, social, security, other
- Assigns an **urgency level**: low, normal, high, urgent
- Extracts key entities (dates, amounts, contact info)
- Falls back to rule-based heuristics when AI is unavailable

### 💬 AI Reply Suggestions
- Generates context-aware reply drafts for any email
- Tone control: professional, friendly, or concise
- Fully editable before sending; tracks which suggestions were used

### 🔔 Follow-up Tracker
- Auto-detects emails likely needing a reply that haven't been answered
- Schedules follow-up reminders (configurable delay, default 48h)
- Status tracking: pending, sent, done, overdue

### 📊 Response Analytics
- Response time metrics (average, p50, p90)
- Resolution rate per category
- Email volume trends over time
- Category and urgency distribution charts

---

## Tech Stack

| Layer        | Technology |
|--------------|------------|
| **Backend**  | Python 3 · FastAPI · SQLAlchemy 2.0 · Alembic · Pydantic v2 |
| **AI**       | OpenAI-compatible LLM gateway (categorizer + reply engine) |
| **Mail**     | IMAP integration + built-in demo inbox seeder |
| **Frontend** | React 19 · Vite · TailwindCSS · Recharts |
| **Database** | MySQL 8 |
| **Server**   | Uvicorn (production) |

---

## Project Structure

```
.
├── backend/
│   ├── app/
│   │   ├── ai/                  # LLM client, categorizer, reply engine
│   │   ├── routers/             # API route handlers
│   │   │   ├── analytics.py
│   │   │   ├── categories.py
│   │   │   ├── emails.py
│   │   │   ├── follow_ups.py
│   │   │   ├── imap.py
│   │   │   ├── replies.py
│   │   │   └── search.py
│   │   ├── services/            # Business logic
│   │   │   ├── analytics_service.py
│   │   │   ├── demo_seeder.py
│   │   │   ├── email_service.py
│   │   │   ├── followup_service.py
│   │   │   ├── imap_client.py
│   │   │   └── reply_service.py
│   │   ├── config.py            # Settings via pydantic-settings
│   │   ├── database.py          # SQLAlchemy engine + session
│   │   ├── main.py              # FastAPI app entry point
│   │   ├── models.py            # SQLAlchemy ORM models
│   │   ├── schemas.py           # Pydantic request/response schemas
│   │   ├── scheduler.py         # Background task scheduler
│   │   └── bootstrap.py         # App startup logic
│   ├── alembic/                 # Database migrations
│   │   └── versions/
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   │   ├── Inbox.jsx
│   │   │   ├── EmailDetail.jsx
│   │   │   ├── FollowUps.jsx
│   │   │   └── Analytics.jsx
│   │   ├── components/
│   │   ├── App.jsx
│   │   ├── api.js
│   │   └── main.jsx
│   └── package.json
└── README.md
```

---

## Getting Started

### Prerequisites

- Python 3.10+
- Node.js 18+
- MySQL 8+

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv .venv
source .venv/bin/activate    # Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env          # then edit with your settings

# Run database migrations
alembic upgrade head

# Start the API server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

API documentation is available at `http://localhost:8000/docs` (Swagger UI).

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start the dev server
npm run dev

# Or build for production
npm run build
```

The frontend runs at `http://localhost:5173` and proxies API calls to the backend.

---

## Environment Variables

Create a `.env` file in `backend/` with the following:

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | SQLAlchemy MySQL connection string | — |
| `OPENAI_API_KEY` | OpenAI-compatible LLM gateway key | — |
| `OPENAI_BASE_URL` | LLM gateway base URL | — |
| `LLM_MODEL` | Default chat model name | `z-ai/glm-5` |
| `LLM_ENABLED` | Master switch for AI features | `true` |
| `IMAP_HOST` | IMAP server host (empty = disabled) | — |
| `IMAP_PORT` | IMAP server port | `993` |
| `IMAP_USER` | IMAP username | — |
| `IMAP_PASSWORD` | IMAP password | — |
| `IMAP_SSL` | Use SSL for IMAP | `true` |
| `DEMO_SEED_ON_START` | Seed demo inbox on first boot | `true` |
| `FOLLOWUP_DELAY_HOURS` | Hours before a follow-up is flagged | `48` |
| `EMAIL_RETENTION_DAYS` | Days to retain emails | `90` |
| `CORS_ORIGINS` | Allowed CORS origins | `*` |

> **No IMAP mailbox?** No problem. Set `DEMO_SEED_ON_START=true` and the app seeds a realistic demo inbox on startup so you can explore all features immediately.

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/emails` | List emails (filter by category, urgency, status) |
| `POST` | `/api/emails` | Ingest a new email |
| `POST` | `/api/emails/{id}/analyze` | Run AI categorization + generate reply suggestions |
| `GET` | `/api/replies` | List reply suggestions |
| `POST` | `/api/replies/{id}/send` | Send / mark a reply as used |
| `GET` | `/api/follow-ups` | List follow-up reminders |
| `POST` | `/api/follow-ups` | Create a follow-up reminder |
| `PATCH` | `/api/follow-ups/{id}` | Update follow-up status |
| `GET` | `/api/analytics` | Get response analytics & dashboard metrics |
| `POST` | `/api/imap/fetch` | Trigger an IMAP pull |
| `GET` | `/api/categories` | List all categories |
| `GET` | `/api/search` | Full-text search across emails |

Full interactive docs at `/docs`.

---

## Database Schema

| Table | Description |
|-------|-------------|
| `categories` | Predefined category definitions |
| `emails` | Received emails (sender, subject, body, received_at, category_id, urgency, status) |
| `replies` | Suggested/sent replies (draft, final text, tone, used, sent_at) |
| `follow_ups` | Follow-up reminders (email_id, due_at, status, notes) |
| `metrics_snapshots` | Periodic rolled-up metrics |

Schema changes are managed through Alembic migrations — never modify the database schema directly.

---

## Running Tests

```bash
cd backend
pytest -v
```

---

## License

This project is licensed under the MIT License.

---

## 👤 Author

This project was developed by **Rohit Singh Rathor**.

- GitHub: [@rsr605](https://github.com/rsr605)
