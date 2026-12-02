# Django Product Catalog

A product catalog application with a Django REST API backend and a Vue 3 frontend. The frontend's API client is generated from the backend's OpenAPI schema.

> **Status:** early setup. The Django project (`server/`) and the Vue app (`client/`) are scaffolded. The `catalog` app serves products, categories and tags, and the client has Tailwind CSS and an Orval-generated API client.

## Tech stack

| Layer | Tools |
| --- | --- |
| Backend | Python, Django, Django REST Framework, drf-spectacular, django-cors-headers, django-environ, uv |
| Frontend | Vue 3, TypeScript, Vite, Tailwind CSS v4, Pinia, Vue Router, Orval, axios, pnpm |
| Infrastructure | PostgreSQL, Redis (cache), Docker Compose |

## Project layout

- `server/`: the Django REST API.
- `client/`: the Vue 3 single-page app.
- `docker-compose.yaml`: Postgres and Redis for local development.
- `CLAUDE.md`: the coding rules for both apps.

## Prerequisites

- Python 3.14 and [uv](https://docs.astral.sh/uv/)
- Node.js 22+ and [pnpm](https://pnpm.io/)
- Docker with Docker Compose

## Configuration

Backend config lives in `server/.env`. Docker Compose and Django both read it. Copy `server/.env.example` to `server/.env` and fill it in.

| Variable | Example | Used by | Purpose |
| --- | --- | --- | --- |
| `DATABASE_URL` | `postgres://postgres:postgres@localhost:5432/product_catalog` | Django | Postgres connection (`localhost`, because Django runs on the host) |
| `REDIS_URL` | `redis://localhost:6379/0` | Django | Redis cache connection |
| `DJANGO_SECRET_KEY` | (random string) | Django | Secret key |
| `DJANGO_DEBUG` | `True` | Django | Debug mode |
| `DJANGO_ALLOWED_HOSTS` | `localhost,127.0.0.1` | Django | Allowed hosts |
| `CORS_ALLOWED_ORIGINS` | `http://localhost:5173` | Django | Origins allowed to call the API (the Vue dev server) |
| `POSTGRES_USER` | `postgres` | Postgres container | Database user (must match `DATABASE_URL`) |
| `POSTGRES_PASSWORD` | `postgres` | Postgres container | Database password (must match `DATABASE_URL`) |
| `POSTGRES_DB` | `product_catalog` | Postgres container | Database name (must match `DATABASE_URL`) |

Postgres is published on `localhost:5432` and Redis on `localhost:6379`.

For the frontend, copy `client/.env.example` to `client/.env`. It sets `VITE_API_BASE_URL=http://localhost:8000`, which the app uses to call the API and `pnpm api:generate` uses to download the schema.

Don't commit `.env` files.

## Getting started

**1. Start Postgres and Redis** (repo root)

```bash
docker compose up -d
```

**2. Run the backend** (from `server/`)

```bash
uv sync
uv run python manage.py migrate
uv run python manage.py createsuperuser   # optional, for /admin/
uv run python manage.py runserver
```

The API runs at http://localhost:8000.

**3. Generate the API client and run the frontend** (from `client/`, in a second terminal, with the backend running)

```bash
pnpm install
pnpm api:generate
pnpm dev
```

The app runs at http://localhost:5173.

## API documentation

With the backend running:

| URL | What |
| --- | --- |
| http://localhost:8000/api/schema/ | OpenAPI schema (YAML; add `?format=json` for JSON) |
| http://localhost:8000/api/schema/swagger-ui/ | Swagger UI |
| http://localhost:8000/api/schema/redoc/ | ReDoc |
| http://localhost:8000/admin/ | Django admin |

## Architecture rules

### Backend

A request flows `urls.py → APIView → <Model>Service → <Model>Manager / QuerySet → Model`.

- Every model has its own service file and manager file.
- Managers hold all reusable queries, as custom `QuerySet` methods.
- Services hold all business logic, writes and transactions. Views never query the database directly.
- Choices (`TextChoices` / `IntegerChoices`) live in their own files under `choices/`, never inline in models.
- Every endpoint is an `APIView`, with no ViewSets or generic views. Each method is decorated with `@extend_schema` so the OpenAPI schema is complete and fully typed.
- Serializers are `ModelSerializer`s unless a payload isn't backed by a model.

### Frontend

Data flows `Page → Component → Pinia store → Orval-generated client → Django API`.

- Orval generates the API functions and TypeScript types from the drf-spectacular schema. `pnpm api:generate` runs `client/scripts/generate-api.sh`, which downloads the schema from the running backend, runs Orval, and deletes the downloaded schema. The output in `src/api/generated/` is gitignored. Don't edit generated code. Run `pnpm api:generate` again whenever the backend API changes.
- Only Pinia stores call the API. Pages and components go through stores.
- Pages only provide the outer layout. Everything shown inside a page is a component.

### Changing the API

1. Change the backend: model → manager → service → serializer → view with `@extend_schema`.
2. Check the schema: `uv run python manage.py spectacular --validate --fail-on-warn --file schema.yml`.
3. Regenerate the client: `pnpm api:generate`.
4. Use the new functions and types in the relevant store, then in components.

## Common commands

**Backend** (from `server/`)

| Command | Description |
| --- | --- |
| `uv sync` | Install dependencies |
| `uv add <pkg>` | Add a dependency |
| `uv run python manage.py runserver` | Start the dev server |
| `uv run python manage.py makemigrations` | Create migrations |
| `uv run python manage.py migrate` | Apply migrations |
| `uv run python manage.py test` | Run tests |
| `uv run python manage.py spectacular --validate --fail-on-warn --file schema.yml` | Validate the OpenAPI schema |

**Frontend** (from `client/`)

| Command | Description |
| --- | --- |
| `pnpm install` | Install dependencies |
| `pnpm dev` | Start the dev server |
| `pnpm api:generate` | Download the schema from the running backend, regenerate the API client, delete the schema |
| `pnpm build` | Production build |
| `pnpm lint` | Lint |
| `pnpm type-check` | Type-check |

## Conventions

The full coding rules for both apps are in [CLAUDE.md](CLAUDE.md), and Claude Code follows them too. Read it before contributing.
