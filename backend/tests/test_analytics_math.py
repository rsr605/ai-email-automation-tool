# Competitive Edge — 7 Killer Features

## Overview
Add 7 features that put MailMind ahead of Superhuman, Front, and Missive.

## Features
1. **AI Thread Summarization** — One-click summary of email content + thread context
2. **Command Palette (Cmd+K)** — Universal search + action bar
3. **Keyboard Shortcuts** — Full J/K/E/S/R/A navigation
4. **Undo Send** — 10-second cancel window after sending
5. **AI Intent Detection** — "Requesting meeting", "Asking for payment", etc.
6. **Read Receipts** — Track when sent emails are opened
7. **Thread Grouping** — Group emails by conversation

## Database Changes
### Modified: `emails`
- `thread_id` VARCHAR(100) nullable, indexed — groups conversation emails
- `intent` VARCHAR(40) nullable — AI-detected sender intent
- `ai_summary` TEXT nullable — cached AI summary

### New: `sent_email_tracking`
- id, reply_id (FK replies), recipient, subject, sent_at, undo_expires_at (nullable), is_undone (bool), opened_at (nullable), open_count (int default 0), tracking_id (String unique)

## Backend
- AI: add `summarize()` and `detect_intent()` to AI layer
- Categorizer: return intent alongside sentiment
- New routers: `/api/emails/{id}/summarize`, `/api/sent-tracking/{tracking_id}/open` (pixel endpoint)
- Enhanced replies: undo send endpoint
- Enhanced emails list: `thread` grouping support

## Frontend
- `CommandPalette.jsx` — Cmd+K overlay
- `useKeyboardShortcuts` hook
- Undo send toast/notification
- Read receipt indicators on sent replies
- Thread grouping in inbox
- Intent badges
- Summary panel in EmailDetail

## Acceptance Criteria
- [ ] AI summary generates 2-3 sentence summary of any email
- [ ] Cmd+K opens command palette, can navigate/search/act
- [ ] J/K navigates inbox, E archives, S snoozes, R focuses reply
- [ ] Undo Send shows 10s cancel window after sending
- [ ] Intent detected and shown as badge on emails
- [ ] Read receipts track opens with tracking pixel
- [ ] Thread grouping collapses related emails
- [ ] All existing features still work
- [ ] Tests pass
