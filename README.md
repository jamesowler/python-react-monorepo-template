# Python + React Monorepo Template

Reusable starter template for a Python FastAPI + React TypeScript monorepo:

- **Backend:** FastAPI, Python 3.15 (configurable), Async SQLAlchemy 2.0 + `aiosqlite`, sync Alembic (`render_as_batch=True`), `uv`, `ruff`, `ty`, `pytest`, structured logging, OpenAPI export
- **Frontend:** React 19, TypeScript (strict), Tailwind CSS v4, Vite, `pnpm`, ESLint, Prettier, `openapi-typescript`
- **Infra & DX:** Multi-stage Dockerfiles (`dev` + `prod`), `compose.yaml` + `compose.override.yaml`, `justfile`, `.pre-commit-config.yaml` (commit + pre-push), `.editorconfig`, `.vscode/extensions.json`, `docs/` (`architecture.md`, `adr/`, `specs/_template.md`), `AGENTS.md`

## Usage

```bash
python3 scripts/render_template.py \
  --dest /path/to/my-new-app \
  --name my-new-app \
  --description "Short description of the app"
```

### Optional Flags

- `--package my_new_app` — override Python package name (defaults to snake_case of `--name`)
- `--title "My New App"` — override display title (defaults to Title Case of `--name`)
- `--python-version 3.15` — override Python version (default: `3.15`)
- `--with-pydantic-ai` — include `pydantic-ai`, `agents/` package, and `ANTHROPIC_API_KEY` env template
- `--force` — allow rendering into an existing non-empty directory (preserves `.git` and `.env`)

### After Rendering

```bash
cd /path/to/my-new-app
cp .env.example .env
just sync
just gen-types
just check
```
