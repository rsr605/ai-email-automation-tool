# Infrastructure

## Env vars (stored via backend env_keys → /workspace/backend/.env)
| key | tag/source | notes |
|-----|-----------|-------|
| DATABASE_URL | static compound | mysql+pymysql://user:pass@host:port/db |
| OPENAI_API_KEY | create_openai_api_key | is_secret=True |
| OPENAI_BASE_URL | create_openai_api_key | LLM gateway base url |
| LLM_MODEL | static | e.g. gpt-4o-mini |
| LLM_ENABLED | static | "true"/"false" master switch |
| IMAP_HOST | static | empty=disabled |
| IMAP_PORT | static | default 993 |
| IMAP_USER | static | |
| IMAP_PASSWORD | static | is_secret=True |
| IMAP_SSL | static | default true |
| DEMO_SEED_ON_START | static | "true" — seed demo inbox on first boot |
| EMAIL_RETENTION_DAYS | static | default 90 |
| FOLLOWUP_DELAY_HOURS | static | default 48 |
| CORS_ORIGINS | static | "*" in dev |

DATABASE_URL is built as a compound static string with `{{DATABASE_USER}}` etc. template placeholders.

## Background services
- **backend**: `cd /workspace/backend && uvicorn app.main:app --host 0.0.0.0 --port 8000`
  - serves API at `/api/*` and built frontend at `/` (from frontend/dist via StaticFiles)
- (scheduler runs in-process inside backend — no separate service)

## Caddy proxy
- type=reverse_proxy, path=/, target_port=8000

## Ports
- 8000 — backend (only exposed port)

## Setup script (managed) — runs on every container start
1. `cd /workspace/backend && pip install -r requirements.txt`
2. `cd /workspace/backend && alembic upgrade head`
3. `cd /workspace/frontend && npm ci && npm run build` (output to frontend/dist)
4. (lifespan in app handles demo seeding on first boot if DEMO_SEED_ON_START=true)
