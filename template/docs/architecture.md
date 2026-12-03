# Architecture

Living technical overview of `__PROJECT_SLUG__`. Update this document when lasting architectural changes ship; use `docs/specs/` for feature plans and `docs/adr/` for decision records.

## Repository Layout

- `backend/` — Python __PYTHON_VERSION__ FastAPI application (`src/__PACKAGE_NAME__/`), Alembic migrations, and `pytest` suite managed with `uv`.
- `frontend/` — React + TypeScript + Tailwind CSS + Vite SPA managed with `pnpm`.
- `data/` — Local SQLite database directory (database files are gitignored).
- `docs/` — Living architecture docs, ADRs (`docs/adr/`), and feature specs (`docs/specs/`).
- `compose.yaml` + `compose.override.yaml` — Production-like and hot-reload dev Docker Compose configurations.
- `justfile` — Root task runner for local dev, migrations, codegen, linting, typechecking, and tests.

## Backend (`backend/src/__PACKAGE_NAME__/`)

- **Framework:** FastAPI (`main.py` app factory with `lifespan` disposing the DB engine on shutdown).
- **Layering:**
  - `api/v1/` — HTTP routes and FastAPI dependencies (`api/deps.py`).
  - `schemas/` — Pydantic v2 request/response DTOs (kept separate from ORM models).
  - `services/` — Application/business logic coordinating domain operations and persistence.
  - `logging.py` — Stdlib logging configuration (human-readable in dev, JSON in prod, driven by `LOG_LEVEL`).
  - `openapi.py` — Exports FastAPI's OpenAPI schema for frontend TypeScript type generation (`just gen-types`).
  - `db/` — Async SQLAlchemy 2.0 (`Mapped` / `mapped_column`) models (`db/models/`), repositories (`db/repositories/`), `Base` with explicit `MetaData` naming conventions (`db/base.py`), and session management (`db/session.py`).
- **Database (SQLite):**
  - Runtime uses `sqlite+aiosqlite://...` with `AsyncSession(expire_on_commit=False)`.
  - Every SQLite connection enables `PRAGMA foreign_keys=ON`, `PRAGMA journal_mode=WAL`, and `PRAGMA busy_timeout=5000`.
  - Production container runs Uvicorn with `--workers 1` to avoid SQLite write-lock contention.
- **Migrations (Alembic):**
  - `backend/alembic/env.py` converts `sqlite+aiosqlite://` to sync `sqlite://` (`pool.NullPool`) with `render_as_batch=True` for SQLite `ALTER TABLE` support.
  - `backend/docker-entrypoint.sh` runs `alembic upgrade head` once at container startup (controlled via `RUN_MIGRATIONS_ON_STARTUP`), keeping `uvicorn --reload` fast in dev.

## Frontend (`frontend/`)

- **Stack:** React 19, TypeScript (strict), Tailwind CSS v4 (`@tailwindcss/vite`), Vite, `pnpm`, ESLint, Prettier.
- **API Types (`just gen-types`):** Generates `frontend/src/api/schema.d.ts` directly from FastAPI's OpenAPI schema via `openapi-typescript`.
- **API Routing:** Frontend code calls relative `/api/v1/*` paths (`src/api/client.ts`).
  - In dev, Vite proxies `/api` to `VITE_API_PROXY_TARGET` (default `http://localhost:8000`, or `http://backend:8000` in Docker Compose).
  - In prod, `nginx` serves the built static bundle from `dist/` with SPA fallback (`try_files $uri $uri/ /index.html`) and proxies `/api/` to `http://backend:8000`.

## Quality Gates

Run `just check` before committing:
- Backend lint/format: `ruff check` / `ruff format`
- Backend type checking: `ty check`
- Backend tests: `pytest` (isolated per-test SQLite DB + `httpx.AsyncClient`)
- Frontend lint/format/typecheck: `eslint`, `prettier`, `tsc -b --noEmit`
