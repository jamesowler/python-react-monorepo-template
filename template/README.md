# __PROJECT_TITLE__

__PROJECT_DESCRIPTION__

FastAPI on Python __PYTHON_VERSION__ with SQLAlchemy, Alembic and SQLite. React 19 with strict TypeScript, Tailwind CSS 4, Vite 8 and an OpenAPI client.

## Setup

Install uv, just and Node.js 24 LTS (24.15 or newer) with Corepack. Docker Compose 2.24.4+ supports the development port override.

```sh
corepack enable pnpm
cp .env.example .env
```

**First setup after rendering**

```sh
just sync
just gen-types
just check
```

Commit `backend/uv.lock`, `frontend/pnpm-lock.yaml` and `frontend/src/api/schema.d.ts` with the project. Commit only the environment example. Subsequent checkouts should run `just sync-locked` instead of resolving new versions.

## Run locally

| Command | Result |
| --- | --- |
| `just dev` | Compose hot reload on localhost:5173 and localhost:8000, using ./data/app.db |
| `just backend` and `just frontend` | Native servers in separate terminals, using the same local file |
| `just prod` | Production images on port 3000. nginx proxies /api to the internal backend. SQLite uses a named volume |
| `just down` | Stop the Compose services and keep the database volume |

The base Compose file sets production logging. Set `RUN_MIGRATIONS_ON_STARTUP=false` to skip migrations when containers start. Arrange to apply them separately in that case. The native backend recipe runs migrations before starting.

## Make a change

- Import new models in `backend/src/__PACKAGE_NAME__/db/models/__init__.py` so tests and Alembic see the same tables.
- Run `just revision "add_items"`, review the migration, then run `just migrate` and `just migration-check`.
- After API changes, run `just gen-types` and commit the updated schema. Use the typed client in `frontend/src/api/client.ts`.
- Use `just install-hooks` from a Git checkout. Both hooks and local development need `just`, uv and pnpm on PATH.

## Verify

`just check` checks formatting, linting, types and both test suites. Run `just test` for pytest alone or `just test-frontend` for Vitest. Use `just format` to fix formatting and `just build` to build the frontend.

For an end-to-end check, leave `just prod` running and use a second terminal.

```sh
(cd frontend && pnpm exec playwright install chromium)
just test-e2e
```

Playwright uses http://127.0.0.1:3000 by default. Override it with `PLAYWRIGHT_BASE_URL`. CI checks for stale API types, missing migrations and failures in the production stack. See [architecture](docs/architecture.md) and [decision records](docs/adr/).
