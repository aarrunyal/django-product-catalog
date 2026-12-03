# CLAUDE.md

This is a product catalog app. The Django REST API is in `server/`, the Vue 3 SPA is in `client/`, and Postgres and Redis run from `docker-compose.yaml`. The drf-spectacular OpenAPI schema is the contract between backend and frontend, and Orval generates the frontend's API client from it.

The rules below are project rules. Follow them for every change. If a task seems to need an exception, ask first.

## Repo layout

- `server/`: Django + Django REST Framework + drf-spectacular. Managed with **uv**.
- `client/`: Vue 3 + TypeScript + Vite + Tailwind CSS v4 + Pinia + Vue Router + Orval (axios). Managed with **pnpm**.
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
pnpm api:generate                        # downloads the schema from the running backend (VITE_API_BASE_URL), runs Orval, deletes the schema
pnpm build
pnpm lint
pnpm type-check
```

Add Python dependencies with `uv add <pkg>` and JS dependencies with `pnpm add <pkg>`. Never use pip, npm or yarn.

## Backend (`server/`)

### Structure

- Project settings, the root `urls.py` and WSGI/ASGI live in `server/core/`.
- Apps live in `server/apps/<app>/`, with `AppConfig.name = "apps.<app>"`. Code shared across apps (pagination class, schema helpers, base classes) goes in `server/core/base/`.
- Every model subclasses the abstract `BaseModel` from `core.base.models`, which adds `created_at` / `updated_at` / `is_archived`. Being abstract, it has no manager of its own.
- Every model's `<Model>Manager` subclasses `BaseManager` from `core.base.managers`, which provides `non_archived()` and `filter_by_name(name)` (models using it need a `name` field).
- Each app keeps its models, choices and managers in **one module each**: `models.py`, `choices.py` and `managers.py`. Each module holds that layer's code for every model in the app; don't split them into packages.
- Serializers and views are packages with **one file per model**, named after the model: `serializers/product_serializer.py`, `views/product_views.py`. Each app also has `urls.py`, `admin.py` and `tests/`.
- Every model has its own `<Model>Manager` class in `managers.py`, plus a choices class in `choices.py` if it has choices.
- `views/` files contain only class-based views (see **Views** below).

### Request flow

`urls.py → APIView → <Model>Manager → Model`

Imports only go one way: `choices ← managers ← models ← serializers ← views`. Managers use `self.model` and never import model classes.

### Rules

- **Models**: fields, `Meta`, `__str__`, and `objects = <Model>Manager.as_manager()`. No business logic and no query helpers.
- **Choices**: every set of choices is a `models.TextChoices` / `models.IntegerChoices` class in the app's `choices.py`, named `<Model><Field>` (e.g. `ProductStatus`). No inline choice tuples in models or serializers.
- **Managers**: each model has a custom `<Model>Manager(BaseManager)` in `managers.py`. It is a `QuerySet` subclass, registered on the model with `.as_manager()`. No separate `models.Manager` subclasses. Every reusable query is a chainable method here (`active()`, `filter_by_name(name)`, `with_related()`). Don't chain raw `.filter()` calls anywhere except managers.
- **Serializers**: `ModelSerializer` by default, with an explicit `fields` list (never `"__all__"`). Use a plain `Serializer` only for payloads not backed by a model (e.g. an action's input), and add a one-line comment saying why. Serializers validate and shape data but never write: don't call `serializer.save()`.
- **Views**: every view is **class-based**. Every class in a `views/` file is a `rest_framework.views.APIView` subclass. **No function-based views**: no plain Django view functions and no `@api_view`. Also no ViewSets, routers, generic views (`ListCreateAPIView`, …) or mixins. Group one resource's endpoints into classes by URL, e.g. `ProductListView` for `/api/products/` and `ProductDetailView` for `/api/products/<int:pk>/`, with one method per HTTP verb (`get`, `post`, `put`, `patch`, `delete`). Views stay thin: validate with the serializer → serialize the result → return `Response`. No ORM calls in views.
- **Pagination**: `APIView` has no built-in pagination. Call the shared paginator from `core/base` explicitly in the view, and declare the paginated envelope in `responses` so the generated TS type includes `count / next / previous / results`.
- **Schema (critical for Orval)**: drf-spectacular can't infer serializers from an `APIView`, so every handler method needs
  `@extend_schema(operation_id=..., tags=[...], request=..., responses=...)`.
  - `operation_id` is snake_case `<resource>_<action>`: `products_list`, `products_retrieve`, `products_create`, `products_update`, `products_partial_update`, `products_destroy`. Orval turns it into the function name (`productsList`).
  - `tags=["<resource>"]`. Orval splits the generated files by tag.
  - Declare query params with `OpenApiParameter` so they become typed params.
  - The schema must build with no warnings (see the `spectacular` command above). If choices cause an enum-name warning, add the class to `ENUM_NAME_OVERRIDES`.
- **drf-spectacular settings**: `COMPONENT_SPLIT_REQUEST = True`, so the generated types are split (`Product` for responses, `ProductRequest` / `PatchedProductRequest` for request bodies). Schema routes: `/api/schema/`, `/api/schema/swagger-ui/`, `/api/schema/redoc/`.
- **URLs**: include each app's `urls.py` under `/api/` in `core/urls.py`. Resource paths are plural and kebab-case (`/api/products/`, `/api/products/<int:pk>/`).
- **Settings and env**: `core/settings.py` reads all config from `server/.env` through django-environ (`DATABASE_URL`, `REDIS_URL`, `DJANGO_*`, `CORS_ALLOWED_ORIGINS`). Never hardcode secrets or connection details. When you add a setting key, also add it to `server/.env.example`.
- **CORS**: `django-cors-headers`, allowing `http://localhost:5173` in development.
- **Tests**: test manager methods first. Views get request-level tests that check status codes and response shape.

## Frontend (`client/`)

### Structure

- `src/services/AxiosService.ts`: the `AxiosService` class, which owns the axios instance (base URL from `VITE_API_BASE_URL`), its shared `axiosService` instance, and the `apiClient` mutator Orval uses, which delegates to `axiosService.request()`. Put interceptors and default headers in `AxiosService`.
- `src/api/generated/`: Orval output. **Never edit it by hand**; regenerate instead. Endpoint functions are in `endpoints/<tag>/<tag>.ts` (e.g. `@/api/generated/endpoints/products/products`), and types are in `model/`.
- `src/stores/`: Pinia stores, the only code that calls the API.
- `src/pages/`: route-level pages, outer layer only.
- `src/components/layout/`: the app shell, header and nav.
- `src/components/<feature>/`: feature components (e.g. `components/product/`).
- `src/router/`: route definitions.

### Orval

- The config is in `client/orval.config.ts`, and `package.json` has the script `"api:generate": "sh scripts/generate-api.sh"`. Always run `pnpm api:generate`, never `orval` directly.
- `client/scripts/generate-api.sh` downloads the drf-spectacular schema from `${VITE_API_BASE_URL}/api/schema/?format=json` (read from `client/.env`) to a temporary `client/schema.json`, runs Orval on that file, and deletes it afterwards, even if generation fails. The backend must be running.
- `src/api/generated/` and `schema.json` are gitignored. Regenerate after cloning or pulling API changes.
- Output settings: `client: 'axios-functions'`, `mode: 'tags-split'`, target `src/api/generated/endpoints`, schemas in `src/api/generated/model`, `clean: true`, and `override.mutator` pointing to `apiClient` in `src/services/AxiosService.ts`.
- The mutator returns `response.data`, so generated functions resolve to the typed response body.
- Keep `client: 'axios-functions'`. Don't switch to the `vue-query` client, which puts API calls in components.

### Rules

- **API calls only in stores.** Only `src/stores/**` may import functions from `@/api/generated`. Pages and components never import axios, `AxiosService` or generated functions. Components may use `import type` from `@/api/generated/model` to type props. When the client is scaffolded, enforce this with `@typescript-eslint/no-restricted-imports` (`allowTypeImports: true`).
- **Stores**: one Pinia setup store per resource (`stores/product.ts` → `useProductStore`). Each holds its data plus `loading`, `error` and pagination state. Actions wrap the generated functions. Use the generated types (`Product`, `ProductRequest`, `PatchedProductRequest`, `PaginatedProductList`) and never hand-write API types.
- **Pages are the outer layer only.** A page renders a layout component and feature components, and passes route params down as props. No API calls, no store logic, no feature markup or styling. Anything that appears inside a page is a component.
- **Components**: `<script setup lang="ts">`, PascalCase file names, grouped by feature folder. They read state from stores and call store actions, including the initial fetch (e.g. in `onMounted`). Prefer one container component that talks to the store and passes data to presentational children through props/emits.
- **Env**: `VITE_API_BASE_URL` in `client/.env`. Every key is listed in `client/.env.example`.
- **Styling**: Tailwind CSS v4 through `@tailwindcss/vite`. The entry stylesheet is `src/assets/main.css` (`@import "tailwindcss";`), imported in `main.ts`. There is no `tailwind.config.js`; theme customization goes in `main.css` with `@theme`.

## Changing the API (end to end)

1. Backend: model/choices → manager → serializer → `APIView` with `@extend_schema` → `urls.py`. Add a migration if models changed.
2. Run `uv run python manage.py spectacular --validate --fail-on-warn --file schema.yml`. It must pass.
3. With the backend running, run `pnpm api:generate` in `client/`.
4. Add or update the store action that uses the new generated function.
5. Update components, then run `pnpm type-check`.

Never fix a frontend type error by editing `src/api/generated/`. Fix the backend schema and regenerate.

## Never

- Function-based views (plain view functions or `@api_view`)
- ViewSets, routers, generic views or mixins
- ORM queries or business logic in views or serializers, or `serializer.save()` in views
- Choices defined inline instead of in `choices.py`
- A model without its own `<Model>Manager` (registered with `.as_manager()`)
- `fields = "__all__"`, or a plain `Serializer` for model data without a stated reason
- An `APIView` method without `@extend_schema`
- Hand-editing `client/src/api/generated/`
- API calls (axios, fetch, generated functions) outside `src/stores/`
- Logic, API calls or feature markup in `src/pages/`
- pip / npm / yarn instead of uv / pnpm
