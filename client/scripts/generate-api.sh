#!/bin/sh
# Download the OpenAPI schema from the running backend, generate the Orval
# client from it, then delete the schema. Run with `pnpm api:generate`.
set -eu

cd "$(dirname "$0")/.."

# VITE_API_BASE_URL comes from client/.env
if [ -f .env ]; then
  set -a; . ./.env; set +a
fi
: "${VITE_API_BASE_URL:?Set VITE_API_BASE_URL in client/.env}"

SCHEMA_FILE=schema.json
trap 'rm -f "$SCHEMA_FILE"' EXIT
trap 'exit 1' INT TERM

curl --fail --silent --show-error \
  "${VITE_API_BASE_URL%/}/api/schema/?format=json" -o "$SCHEMA_FILE"

pnpm exec orval
