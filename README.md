# Django Product Catalog

A product catalog application with a Django REST API backend and a Vue 3 frontend. The frontend's API client is generated from the backend's OpenAPI schema.

> **Status:** early development. The `catalog` API serves products, categories and tags with search, filters and pagination. The client has a product listing page with search, category and tag filters.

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
| `SECRET_KEY` | (random string) | Django | Secret key |
| `DEBUG` | `True` | Django | Debug mode |
| `ALLOWED_HOSTS` | `localhost,127.0.0.1` | Django | Allowed hosts |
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
uv run python manage.py loaddata catalog  # optional, sample data (needs DEBUG=True)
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
| http://localhost:8000/admin/ | Django admin (Unfold theme; log in with a superuser) |

## Architecture rules

### Backend

A request flows `urls.py → APIView → <Model>Manager → Model`.

- Every model has its own manager.
- Managers hold all reusable queries, as custom `QuerySet` methods.
- Views never query the database directly.
- Choices (`TextChoices` / `IntegerChoices`) live in their own files under `choices/`, never inline in models.
- Every endpoint is an `APIView`, with no ViewSets or generic views. Each method is decorated with `@extend_schema` so the OpenAPI schema is complete and fully typed.
- Serializers are `ModelSerializer`s unless a payload isn't backed by a model.

### Frontend

Data flows `Page → Component → Pinia store → Orval-generated client → Django API`.

- Orval generates the API functions and TypeScript types from the drf-spectacular schema. `pnpm api:generate` runs `client/scripts/generate-api.sh`, which downloads the schema from the running backend, runs Orval, and deletes the downloaded schema. Functions go to `src/api/endpoints/` and types to `src/api/model/`. All of `src/api/` is gitignored. Don't edit generated code. Run `pnpm api:generate` again whenever the backend API changes.
- Generated functions send their requests through the axios instance in `src/helper/axios.ts`.
- Only Pinia stores call the API. Pages and components go through stores.
- Pages only provide the outer layout. Everything shown inside a page is a component.
- UI building blocks are [shadcn-vue](https://www.shadcn-vue.com/) components in `src/components/ui/`, added with `pnpm dlx shadcn-vue@latest add <component>`.
- Feature components live in `src/components/<feature>/` (`product/`, `filter/`), and the app shell is in `src/components/layout/`.

### Changing the API

1. Change the backend: model → manager → serializer → view with `@extend_schema`.
2. Regenerate the client: `pnpm api:generate`.
3. Use the new functions and types in the relevant store, then in components.

## Common commands

**Backend** (from `server/`)

| Command | Description |
| --- | --- |
| `uv sync` | Install dependencies |
| `uv run python manage.py runserver` | Start the dev server |
| `uv run python manage.py makemigrations` | Create migrations |
| `uv run python manage.py migrate` | Apply migrations |
| `uv run python manage.py loaddata catalog` | Load sample data: 10 categories, 10 tags, 100 products from `server/fixtures/dev/catalog.json` (only with `DEBUG=True`) |
| `uv run python manage.py createsuperuser` | Create an admin user |

**Frontend** (from `client/`)

| Command | Description |
| --- | --- |
| `pnpm install` | Install dependencies |
| `pnpm dev` | Start the dev server |
| `pnpm api:generate` | Download the schema from the running backend, regenerate the API client, delete the schema |
| `pnpm build` | Production build |
| `pnpm format` | Format the code with Prettier |
| `pnpm type-check` | Type-check |

## Conventions

The full coding rules for both apps are in [CLAUDE.md](CLAUDE.md), and Claude Code follows them too. Read it before contributing.

## Building and previewing the frontend

From `client/`, with the backend running:

```bash
pnpm build     # type-check, then build into client/dist/
pnpm preview   # serve client/dist/ at http://localhost:4173
pnpm preview --port 5173 
```
