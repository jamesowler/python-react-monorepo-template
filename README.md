# Python + React monorepo template

Generate a FastAPI and React application with a SQLite database, a typed API client and a working health page. The backend and frontend have independent dependencies and Docker build contexts. Run shared tasks with `just`.

## Create an application

Use Python 3.11+ to run the generator and its tests. For the app, install [uv](https://docs.astral.sh/uv/), [just](https://just.systems/), and Node.js 24 LTS (24.15 or newer) with Corepack. Use Docker Compose 2.24.4+ for containers.

```sh
python3 scripts/render_template.py \
  --dest ../my-new-app \
  --name my-new-app \
  --description 'Build "great" apps'

cd ../my-new-app
corepack enable pnpm
cp .env.example .env
just sync
just gen-types
just check
```

Run `just dev` and open [localhost:5173](http://localhost:5173). For the production images, run `just prod` and open [localhost:3000](http://localhost:3000). See the [generated README](template/README.md) for native development, migrations and browser tests.

**Before the first push**, commit the generated project including `backend/uv.lock`, `frontend/pnpm-lock.yaml` and `frontend/src/api/schema.d.ts`. Each app resolves its own dependencies once. Subsequent checkouts and CI use `just sync-locked`.

## Generator options

| Flag | Effect |
| --- | --- |
| `--name` | Required project name, converted to a kebab-case distribution name |
| `--dest` | Required directory outside the template source |
| `--package` | Override the Python import name, which defaults to the slug with underscores |
| `--title` | Override the title displayed in the browser |
| `--description` | Set a one-line description |
| `--python-version` | Python major.minor, default 3.15. CI exercises 3.12 and 3.15 |
| `--with-pydantic-ai` | Include Pydantic AI, an agents package and an empty key in the environment example |
| `--force` | Overwrite matching files in a nonempty destination, preserving .git and .env. Back up local edits first |

## Maintain the template

Edit `template/` and [the renderer](scripts/render_template.py). Run `python3 -m unittest discover -s tests -v` from this directory. Run app commands from a disposable generated project to keep local dependencies and locks out of the template.

[Template CI](.github/workflows/template.yml) exercises the default project and a custom import name with AI enabled. It checks packaging, the API schema, both test suites, migrations, the production containers and a Chromium smoke test. Generated apps include [their own workflow](template/.github/workflows/ci.yml) and Dependabot configuration. Existing apps do not automatically inherit changes.
