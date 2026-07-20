# Task: Attractive UI + AI Natural-Language Search

## Goal
1. Modernize the frontend UI to be more visually attractive (gradients, glassmorphism, smoother layout, better badges/cards, polished empty states, animations).
2. Add AI-powered natural-language email search ("easy find"): users type a question like "urgent billing emails from last week" and the AI parses it into structured filters and returns matching emails.

## Backend Changes

### New: `app/ai/search_parser.py`
- `parse_search_query(query: str, *, now: datetime | None = None) -> Optional[SearchFilters]`
- Uses LLM (`chat_json`) to convert a natural-language query into structured filters:
  `SearchFilters(category, urgency, status, keywords, since, until, limit)`.
- Falls back to a simple keyword extraction (returns `SearchFilters(keywords=[query])`) when LLM unavailable or returns invalid JSON.
- `category` must be one of the 8 valid categories (or None); `urgency` one of low/normal/high/urgent (or None); `status` one of pending/analyzed/responded/closed (or None).
- Dates returned as ISO strings relative to `now` (default utcnow).
- Never raises — always returns a usable `SearchFilters`.

### New: `app/routers/search.py`
- `POST /api/emails/search` — body `{ "query": "...", "limit": 20 }`
- Calls `parse_search_query`, then queries the DB (reuse `email_service.list_emails` filters + add `since`/`until`/`keywords` support).
- Returns `EmailListResponse` (same shape as `GET /api/emails`) plus `ai_used` flag + `parsed_filters` for transparency.
- Also returns suggested example queries in the response when the result set is empty or query is short.

### Extend: `app/services/email_service.py`
- Add optional `since`, `until`, `keywords` params to `list_emails`.
- `keywords` matches across subject/body/sender (OR semantics per keyword).
- `since`/`until` filter `received_at`.

### New: `app/schemas.py` additions
- `SearchRequest` (query: str, limit: int = 20)
- `SearchResponse` extends `EmailListResponse` with `ai_used: bool`, `parsed_filters: dict`.

## Frontend Changes

### Global design refresh
- New color palette with gradient accents (indigo→violet brand).
- Glassmorphic sidebar, gradient hero headers per page.
- Polished badges with icons + subtle shadows.
- Card hover lift, smooth transitions, animated loading skeletons.
- Better typography (font weights, sizes, tracking).
- Attractive empty states with illustrations (emoji + copy).

### Inbox page
- Prominent **AI search bar** at the top with a sparkle icon + placeholder "Ask AI: urgent billing emails, unanswered support, …".
- Example query chips below the bar ("Urgent emails", "Unanswered", "Last 7 days", "Billing", "Reset").
- When AI search is active, show the parsed filter chips + result count + a "clear" button.
- Keep existing manual filters below as a secondary row.
- List rows: avatars (initials), better hover states, snippet preview.

### Shared components
- `AISearchBar` component (input + loading state + submit).
- `FilterChips` for displaying parsed filters.
- `Avatar` (initials circle, color derived from sender).

## Acceptance Criteria

### Backend
- [ ] `POST /api/emails/search` returns 200 with `{items, total, ai_used, parsed_filters}`.
- [ ] AI query "urgent billing emails" → returns emails with urgency=urgent AND category=billing (or empty if none, but filter applied).
- [ ] LLM disabled → endpoint still works (keyword fallback), `ai_used=false`.
- [ ] Invalid category/urgency from LLM → coerced to None, no 500.
- [ ] `parse_search_query` never raises; returns a `SearchFilters` with at least `keywords`.
- [ ] Unit tests: `test_search_parser.py` (AI mock + fallback), `test_api_integration.py` add search endpoint test.

### Frontend
- [ ] AI search bar renders in Inbox; typing + submit calls `/api/emails/search`.
- [ ] Parsed filters shown as chips; clearing resets to normal inbox.
- [ ] Example chips trigger searches.
- [ ] No console errors on Inbox, Detail, FollowUps, Analytics pages.
- [ ] Build succeeds (`npm run build` exit 0).

## Edge Cases
- Empty query → return current inbox (no filter) with `ai_used=false`.
- Query referencing nonexistent category → coerced to `other` or dropped.
- LLM timeout → fallback to keyword search within ~5s.
- Result limit capped at 50 to avoid huge payloads.
- Date expressions with no year → assumed current year.

## Tests
- Unit: `test_search_parser.py` — mock `chat_json` to return structured filters; assert normalization + fallback path.
- Integration: extend `test_api_integration.py` with `/api/emails/search` POST tests (AI on + AI off).
- Frontend: build passes; tester verifies AI search bar UX in browser.
