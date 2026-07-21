# Contributing to AI Email Automation Tool

Thanks for your interest in contributing! This guide covers the basics.

## Development Setup

1. **Fork & clone** the repository
2. **Backend** — see [README.md](README.md) → *Getting Started → Backend Setup*
3. **Frontend** — see [README.md](README.md) → *Getting Started → Frontend Setup*
4. Copy `backend/.env.example` to `backend/.env` and fill in your values

## Workflow

1. Create a branch from `main`:
   ```bash
   git checkout -b feature/your-feature-name
   ```
2. Make your changes. Keep commits focused — one logical change per commit.
3. **Add or update tests** for any new or changed behaviour:
   ```bash
   cd backend && pytest -v
   ```
4. Ensure the frontend builds cleanly:
   ```bash
   cd frontend && npm run build
   ```
5. If you changed the database schema, create an Alembic migration:
   ```bash
   cd backend && alembic revision --autogenerate -m "describe the change"
   ```
6. Push your branch and open a Pull Request against `main`.

## Code Style

- **Python**: Follow [PEP 8](https://peps.python.org/pep-0008/). Type hints are required on all public functions.
- **JavaScript/React**: Functional components, hooks, ES modules. No default exports for components (named exports only).
- **Naming**: `snake_case` for Python, `camelCase` for JS variables/functions, `PascalCase` for React components.
- **Error handling**: Never swallow exceptions silently. Log or surface them.

## Database Migrations

- All schema changes go through Alembic migrations — **never** modify the DB schema directly via SQL or an ORM auto-sync.
- Migration files live in `backend/alembic/versions/`.
- Never squash, edit, or reorder migrations that have already been applied.

## Commit Messages

Use the [Conventional Commits](https://www.conventionalcommits.org/) format:

```
<type>: <short description>

[optional body]
```

Types: `feat`, `fix`, `docs`, `refactor`, `test`, `chore`, `perf`

Examples:
```
feat: add weekly summary chart to analytics
fix: handle null category in follow-up scheduler
docs: update API endpoint table in README
test: add coverage for urgent-priority categorization
```

## Reporting Issues

Open a [GitHub Issue](https://github.com/rsr605/ai-email-automation-tool/issues) with:
- A clear title and description
- Steps to reproduce (for bugs)
- Expected vs. actual behaviour
- Screenshots / logs if applicable

## Questions?

Feel free to open an issue with the `question` label.

---

This project was developed by **Rohit Singh Rathor** ([@rsr605](https://github.com/rsr605)).
