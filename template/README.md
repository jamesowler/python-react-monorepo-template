# __PROJECT_TITLE__

__PROJECT_DESCRIPTION__

## Stack

- **Backend:** FastAPI, Python __PYTHON_VERSION__, Async SQLAlchemy 2.0 + `aiosqlite`, Alembic, `uv`, `ruff`, `ty`, `pytest`
- **Frontend:** React, TypeScript, Tailwind CSS v4, Vite, `pnpm`, ESLint, Prettier, `openapi-typescript`
- **Database:** SQLite (local file in `data/app.db` or Docker volume)
- **Containers:** Multi-stage Dockerfiles (`dev` and `prod`) + Docker Compose
- **Task runner:** `just`

## Quick Start

```bash
cp .env.example .env
just sync
just gen-types
```

### Run with Docker Compose

```bash
# Dev stack (hot reload; frontend on :5173, backend on :8000, SQLite in ./data/app.db)
just dev

# Prod-like stack (nginx on :3000 proxying /api -> backend:8000)
just prod
```

### Run Natively (without Docker)

```bash
# Terminal 1
just backend

# Terminal 2
just frontend
```

## Common Commands

```bash
just migrate                  # Apply Alembic migrations
just revision "add_items"     # Autogenerate a new migration
just gen-types                # Regenerate frontend/src/api/schema.d.ts from FastAPI OpenAPI
just lint                     # Run ruff + eslint
just format                   # Format Python (ruff) and frontend (prettier)
just typecheck                # Run ty + tsc
just test                     # Run pytest
just check                    # Run lint, typecheck, and tests
just install-hooks            # Install pre-commit and pre-push hooks
```
