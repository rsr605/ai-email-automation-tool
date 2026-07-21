# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-07-21

### Added
- **Email Categorization** — AI-powered classification by type (work, personal, billing, support, marketing, social, security, other) and urgency (low, normal, high, urgent) with rule-based fallback
- **AI Reply Suggestions** — Context-aware reply draft generation with tone control (professional, friendly, concise)
- **Follow-up Tracker** — Automatic detection of emails needing replies with configurable reminder scheduling
- **Response Analytics Dashboard** — Average/p50/p90 response times, resolution rates, volume trends, category/urgency distribution charts
- **IMAP Integration** — Connect a real mailbox via IMAP, or use the built-in demo inbox seeder
- **AI Natural-Language Search** — Search emails with queries like "urgent billing emails from last week"
- **FastAPI Backend** with SQLAlchemy ORM, Alembic migrations, Pydantic v2 schemas
- **React + Vite + TailwindCSS Frontend** with Recharts analytics visualizations
- **Background Scheduler** — Periodic email fetch + follow-up reminder checker
- **Comprehensive Test Suite** — Unit tests for categorizer, reply engine, search parser, follow-up service, analytics math, and API integration
- Project documentation: README, LICENSE, CONTRIBUTING, CHANGELOG, environment template
