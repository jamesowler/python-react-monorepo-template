# ADR 0001: Monorepo Layout, ORM, Migrations, and Frontend Build

- **Status:** Accepted
- **Date:** __CREATED_DATE__

## Context

We are scaffolding `__PROJECT_SLUG__` as a FastAPI + React + SQLite application using `uv`, `ty`, `ruff`, `pytest`, Alembic, Tailwind CSS, Vite, `pnpm`, and Docker Compose.

## Decisions

1. **Isolated `backend/` and `frontend/` directories with root orchestration (`justfile`, `compose.yaml`).**
   - Keeps Docker build contexts isolated so frontend edits never invalidate backend image layers.
2. **Async SQLAlchemy 2.0 (`Mapped` / `mapped_column`) + `aiosqlite`, with separate Pydantic v2 schemas.**
   - Fits FastAPI's async execution model cleanly without blocking the event loop, gives `ty` full static typing over ORM column expressions without excluding repository files, and allows easy migration to PostgreSQL (`postgresql+asyncpg://`) later if needed.
3. **Synchronous Alembic migrations with `render_as_batch=True`, triggered via `docker-entrypoint.sh`.**
   - Keeps `alembic/env.py` simple, supports SQLite `ALTER TABLE` migrations safely via explicit `MetaData` naming conventions, runs once on container start without interfering with `uvicorn --reload`, and stays toggleable via `RUN_MIGRATIONS_ON_STARTUP`.
4. **React + TypeScript + Tailwind CSS + Vite (`pnpm`), served by `nginx` in production.**
   - Keeps FastAPI as the single backend while providing fast HMR, OpenAPI-generated TypeScript types, and same-origin `/api` proxying in both dev (Vite) and prod (`nginx`).

## Consequences

- ORM models (`db/models/`) and API DTOs (`schemas/`) are maintained separately.
- Async SQLAlchemy requires explicit relationship loading (`selectinload` / `joinedload`) instead of implicit lazy loading.
- SQLite production deployments should run Uvicorn with `--workers 1` to avoid write-lock contention.
