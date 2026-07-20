# Patterns

## Backend (Python/FastAPI)
- **Layers**: routers → services → models. Routers are thin (HTTP only); business logic in services.
- **DB sessions**: dependency `get_db()` yields a session; routers use `Depends(get_db)`. Never commit in models.
- **Errors**: raise `HTTPException(status_code, detail)`. Services raise domain exceptions; routers translate.
- **Config**: single `app.config.settings` object (Pydantic BaseSettings reading env). No scattered `os.getenv`.
- **Async**: FastAPI handlers may be sync or async; the scheduler uses `asyncio` tasks. DB access is synchronous
  (SQLAlchemy sync) — fine for this scale; avoids async-SQLALchemy complexity.
- **AI calls**: wrapped in try/except in services; on any failure, fall back to rule-based. Never let AI failure
  break the request.
- **Migrations**: every schema change via Alembic (`alembic revision --autogenerate` + commit). Never raw SQL in app.
- **Naming**: snake_case for python/files; PascalCase for ORM/Pydantic classes; lower_case table names (plural).

## Frontend (React)
- **Structure**: functional components, hooks. Pages in `pages/`, reusable UI in `components/`.
- **State**: per-page local state via hooks; no global store needed at this scale. API layer in `src/api.js`.
- **Styling**: TailwindCSS utility classes; consistent color tokens per urgency/category.
- **API**: fetch wrapper with base URL from env (`VITE_API_BASE` or relative `/api`).
- **Loading/error states**: every data fetch shows skeleton/error UI.

## Testing
- **Unit tests** (pytest): categorizer rules, reply engine prompts, analytics computations, follow-up scheduling.
- **Integration tests** (pytest + TestClient): API endpoints with in-memory or temp MySQL — full request/response.
- **Fixtures**: demo emails fixture for consistent test inputs.
- **Naming**: `test_<unit>_<scenario>.py` / functions `test_<behavior>`.

## Security
- Env-only secrets; never hardcode. `.env` never committed (gitignored).
- LLM key never logged; only token counts logged.
- IMAP creds only in env; IMAP disabled unless all 4 present.
- Pydantic validation on every input; SQL via ORM only (no string interpolation).
- Email bodies considered PII — retention configurable.
