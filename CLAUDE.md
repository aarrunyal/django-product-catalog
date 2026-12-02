# CLAUDE.md

This is a product catalog app. The Django REST API is in `server/`, the Vue 3 SPA is in `client/`, and Postgres and Redis run from `docker-compose.yaml`. The drf-spectacular OpenAPI schema is the contract between backend and frontend, and Orval generates the frontend's API client from it.

The rules below are project rules. Follow them for every change. If a task seems to need an exception, ask first.

## Repo layout

- `server/`: Django + Django REST Framework + drf-spectacular. Managed with **uv**.
- `client/`: Vue 3 + TypeScript + Vite + Pinia + Vue Router + Orval (axios). Managed with **pnpm**.
- `docker-compose.yaml`: Postgres + Redis, published on `localhost:5432` and `localhost:6379`. It reads `server/.env`, and Django reads the same file. Every key is listed in `server/.env.example`.

## Commands

```bash
# Infra (repo root)
docker compose up -d

# Backend (run from server/)
uv sync
uv run python manage.py makemigrations
uv run python manage.py migrate
uv run python manage.py runserver        # http://localhost:8000
uv run python manage.py test
uv run python manage.py spectacular --validate --fail-on-warn --file schema.yml   # must pass; don't commit schema.yml

# Frontend (run from client/)
pnpm install
pnpm dev                                 # http://localhost:5173
pnpm api:generate                        # Orval against the running backend's /api/schema/
pnpm build
pnpm lint
pnpm type-check
```

Add Python dependencies with `uv add <pkg>` and JS dependencies with `pnpm add <pkg>`. Never use pip, npm or yarn.

## Backend (`server/`)

### Structure

- Project settings, the root `urls.py` and WSGI/ASGI live in `server/config/`.
- Apps live in `server/apps/<app>/`, with `AppConfig.name = "apps.<app>"`. Code shared across apps (pagination class, schema helpers, base classes) goes in `apps/core/`.
- Each app splits its code into the packages `models/`, `choices/`, `managers/`, `services/`, `serializers/` and `views/`, plus `urls.py`, `admin.py` and `tests/`.
- Each package has **one file per model**, named after the model: `models/product.py`, `choices/product_choices.py`, `managers/product_manager.py`, `services/product_service.py`, `serializers/product_serializer.py`, `views/product_views.py`.
- Every model has its own manager file and service file, plus a choices file if it has choices.
- `views/` files contain only class-based views (see **Views** below).
- Import every model in `models/__init__.py`, because Django only finds models imported there.

### Request flow

`urls.py → APIView → <Model>Service → <Model>Manager / QuerySet → Model`

Imports only go one way: `choices ← managers ← models ← services / serializers ← views`. Managers use `self.model` and never import model classes.

### Rules

- **Models**: fields, `Meta`, `__str__`, and `objects = <Model>Manager()`. No business logic and no query helpers.
- **Choices**: every set of choices is a `models.TextChoices` / `models.IntegerChoices` class in `choices/<model>_choices.py`, named `<Model><Field>` (e.g. `ProductStatus`). No inline choice tuples in models or serializers.
- **Managers**: each model has a custom `QuerySet` and a manager built with `models.Manager.from_queryset(...)`. Every reusable query is a chainable method here (`active()`, `search(term)`, `with_related()`). Don't chain raw `.filter()` calls anywhere except managers and services.
- **Services**: each model has a `<Model>Service` class, the only entry point for business operations on that model: list/get/create/update/delete and any domain actions. All writes happen here. Wrap a write in `transaction.atomic` when it touches more than one row or model. When a lookup should return 404, the service raises DRF's `NotFound`.
- **Serializers**: `ModelSerializer` by default, with an explicit `fields` list (never `"__all__"`). Use a plain `Serializer` only for payloads not backed by a model (e.g. an action's input), and add a one-line comment saying why. Serializers validate and shape data but never write: don't call `serializer.save()`. Pass `serializer.validated_data` to the service instead.
- **Views**: every view is **class-based**. Every class in a `views/` file is a `rest_framework.views.APIView` subclass. **No function-based views**: no plain Django view functions and no `@api_view`. Also no ViewSets, routers, generic views (`ListCreateAPIView`, …) or mixins. Group one resource's endpoints into classes by URL, e.g. `ProductListView` for `/api/products/` and `ProductDetailView` for `/api/products/<int:pk>/`, with one method per HTTP verb (`get`, `post`, `put`, `patch`, `delete`). Views stay thin: validate with the serializer → call the service → serialize the result → return `Response`. No ORM calls in views.
- **Pagination**: `APIView` has no built-in pagination. Call the shared paginator from `apps/core` explicitly in the view, and declare the paginated envelope in `responses` so the generated TS type includes `count / next / previous / results`.
- **Schema (critical for Orval)**: drf-spectacular can't infer serializers from an `APIView`, so every handler method needs
  `@extend_schema(operation_id=..., tags=[...], request=..., responses=...)`.
  - `operation_id` is snake_case `<resource>_<action>`: `products_list`, `products_retrieve`, `products_create`, `products_update`, `products_partial_update`, `products_destroy`. Orval turns it into the function name (`productsList`).
  - `tags=["<resource>"]`. Orval splits the generated files by tag.
  - Declare query params with `OpenApiParameter` so they become typed params.
  - The schema must build with no warnings (see the `spectacular` command above). If choices cause an enum-name warning, add the class to `ENUM_NAME_OVERRIDES`.
- **drf-spectacular settings**: `COMPONENT_SPLIT_REQUEST = True`, so the generated types are split (`Product` for responses, `ProductRequest` / `PatchedProductRequest` for request bodies). Schema routes: `/api/schema/`, `/api/schema/swagger-ui/`, `/api/schema/redoc/`.
- **URLs**: include each app's `urls.py` under `/api/` in `config/urls.py`. Resource paths are plural and kebab-case (`/api/products/`, `/api/products/<int:pk>/`).
- **Settings and env**: `config/settings.py` reads all config from `server/.env` through django-environ (`DATABASE_URL`, `REDIS_URL`, `DJANGO_*`, `CORS_ALLOWED_ORIGINS`). Never hardcode secrets or connection details. When you add a setting key, also add it to `server/.env.example`.
- **CORS**: `django-cors-headers`, allowing `http://localhost:5173` in development.
- **Tests**: test services and manager methods first. Views get request-level tests that check status codes and response shape.

## Frontend (`client/`)

### Structure

- `src/api/http.ts`: the axios instance and the `apiClient` mutator Orval uses. Its base URL comes from `VITE_API_BASE_URL`.
- `src/api/generated/`: Orval output. **Never edit it by hand**; regenerate instead.
- `src/stores/`: Pinia stores, the only code that calls the API.
- `src/pages/`: route-level pages, outer layer only.
- `src/components/layout/`: the app shell, header and nav.
- `src/components/<feature>/`: feature components (e.g. `components/product/`).
- `src/router/`: route definitions.

### Orval

- The config is in `client/orval.config.ts`, and `package.json` has the script `"api:generate": "orval"`.
- Input is the drf-spectacular schema endpoint: `http://localhost:8000/api/schema/?format=json`.
- Output settings: `client: 'axios-functions'`, `mode: 'tags-split'`, target `src/api/generated`, schemas in `src/api/generated/model`, `clean: true`, and `override.mutator` pointing to `apiClient` in `src/api/http.ts`.
- The mutator returns `response.data`, so generated functions resolve to the typed response body.
- Keep `client: 'axios-functions'`. Don't switch to the `vue-query` client, which puts API calls in components.

### Rules

- **API calls only in stores.** Only `src/stores/**` may import functions from `@/api/generated`. Pages and components never import axios, `http.ts` or generated functions. Components may use `import type` from `@/api/generated/model` to type props. When the client is scaffolded, enforce this with `@typescript-eslint/no-restricted-imports` (`allowTypeImports: true`).
- **Stores**: one Pinia setup store per resource (`stores/product.ts` → `useProductStore`). Each holds its data plus `loading`, `error` and pagination state. Actions wrap the generated functions. Use the generated types (`Product`, `ProductRequest`, `PatchedProductRequest`, `PaginatedProductList`) and never hand-write API types.
- **Pages are the outer layer only.** A page renders a layout component and feature components, and passes route params down as props. No API calls, no store logic, no feature markup or styling. Anything that appears inside a page is a component.
- **Components**: `<script setup lang="ts">`, PascalCase file names, grouped by feature folder. They read state from stores and call store actions, including the initial fetch (e.g. in `onMounted`). Prefer one container component that talks to the store and passes data to presentational children through props/emits.
- **Env**: `VITE_API_BASE_URL` in `client/.env`.

## Changing the API (end to end)

1. Backend: model/choices → manager → service → serializer → `APIView` with `@extend_schema` → `urls.py`. Add a migration if models changed.
2. Run `uv run python manage.py spectacular --validate --fail-on-warn --file schema.yml`. It must pass.
3. With the backend running, run `pnpm api:generate` in `client/`.
4. Add or update the store action that uses the new generated function.
5. Update components, then run `pnpm type-check`.

Never fix a frontend type error by editing `src/api/generated/`. Fix the backend schema and regenerate.

## Never

- Function-based views (plain view functions or `@api_view`)
- ViewSets, routers, generic views or mixins
- ORM queries or business logic in views or serializers, or `serializer.save()` in views
- Choices defined inline instead of in `choices/`
- A model without its own manager and service file
- `fields = "__all__"`, or a plain `Serializer` for model data without a stated reason
- An `APIView` method without `@extend_schema`
- Hand-editing `client/src/api/generated/`
- API calls (axios, fetch, generated functions) outside `src/stores/`
- Logic, API calls or feature markup in `src/pages/`
- pip / npm / yarn instead of uv / pnpm
