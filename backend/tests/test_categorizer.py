# Major Feature Expansion — 12 New Features

## Overview
Add 12 high-impact features to the existing AI Email Automation Tool:
1. Email Templates & Snippets
2. Sentiment Analysis
3. Multi-Account / Multi-Mailbox Support
4. Smart Rules & Automation Engine
5. Scheduled Sending
6. Team Collaboration (assignments, notes, shared inbox)
7. Contact Management & Sender Profiles
8. Bulk Actions
9. Real-Time Notifications & Webhooks
10. Mobile-Responsive / PWA
11. Email Archiving & Snooze
12. Dark Mode / Theme Switcher

## Database Changes (single Alembic migration)

### New Tables
- `templates` — id, user_id, name, subject, body, category_id (nullable), tone, created_at, updated_at
- `mail_accounts` — id, user_id, email_address, imap_host, imap_port, imap_password, smtp_host, smtp_port, smtp_password, is_active, last_synced_at, created_at
- `automation_rules` — id, user_id, name, conditions (JSON), actions (JSON), is_active, priority, created_at, updated_at
- `contacts` — id, user_id, email, name, company, phone, notes, created_at, updated_at
- `email_notes` — id, email_id, user_id, body, created_at
- `notifications` — id, user_id, type, title, message, related_email_id, is_read, created_at
- `webhooks` — id, user_id, url, events (JSON), is_active, secret, created_at

### Modified Tables
- `emails` — add `sentiment` (VARCHAR), `snoozed_until` (DateTime nullable), `is_archived` (Boolean default false), `assigned_to` (FK users.id nullable), `mail_account_id` (FK nullable)
- `replies` — add `scheduled_at` (DateTime nullable), `is_scheduled` (Boolean default false)

## Backend Changes

### New Models (models.py)
All new ORM models + relationships.

### New Services
- `template_service.py` — CRUD templates
- `contact_service.py` — CRUD contacts, auto-extract from emails
- `automation_service.py` — rule evaluation + execution engine
- `notification_service.py` — create, list, mark-read
- `bulk_service.py` — bulk categorize/archive/snooze/assign
- `mail_account_service.py` — multi-account CRUD + sync

### Enhanced Services
- `email_service.py` — add snooze, archive, bulk operations
- `reply_service.py` — add schedule + scheduled dispatch
- `analytics_service.py` — add sentiment breakdown
- `scheduler.py` — add scheduled-reply dispatch + automation rule execution + notification generation

### Enhanced AI
- `categorizer.py` — return sentiment (positive/neutral/negative/angry)

### New Routers
- `templates.py`, `contacts.py`, `automation.py`, `notifications.py`, `webhooks.py`

### Enhanced Routers
- `emails.py` — add snooze, archive, bulk endpoints, assignment
- `replies.py` — add schedule endpoint
- `analytics.py` — add sentiment data

## Frontend Changes

### New Pages
- `Templates.jsx` — manage templates
- `Contacts.jsx` — contact directory with profiles
- `Notifications.jsx` — notification feed

### Enhanced Pages
- `Inbox.jsx` — bulk select, snooze, archive, sentiment badges, account filter
- `EmailDetail.jsx` — notes, assignment, sentiment display, scheduled send, template insertion
- `Settings.jsx` — automation rules, webhook config, mail accounts
- `Analytics.jsx` — sentiment breakdown chart

### New Components
- `BulkActionBar.jsx` — bulk action toolbar
- `ThemeToggle.jsx` — dark mode switch
- `NotificationBell.jsx` — notification dropdown
- `SentimentBadge.jsx` — sentiment indicator

### Theme System
- CSS dark mode via `dark:` classes + `.dark` class on `<html>`
- Theme persisted in localStorage

### PWA
- `manifest.json` in public/
- Service worker registration

## Acceptance Criteria
- [ ] Migration applies cleanly with no data loss
- [ ] Templates CRUD works end-to-end (create, list, use in replies)
- [ ] Sentiment displayed on emails + analytics chart
- [ ] Multiple mail accounts can be configured
- [ ] Automation rules can be created and fire correctly
- [ ] Replies can be scheduled and dispatched by scheduler
- [ ] Emails can be assigned to users with notes
- [ ] Contacts auto-extracted from emails, viewable in directory
- [ ] Bulk actions (categorize, archive, snooze) work on selected emails
- [ ] Notifications generated for new mail, overdue follow-ups
- [ ] App is responsive on mobile, installable as PWA
- [ ] Emails can be snoozed and archived
- [ ] Dark mode toggle works and persists
- [ ] All existing features still work (no regressions)
- [ ] Unit tests pass for all new services
- [ ] Integration tests pass for all new endpoints
