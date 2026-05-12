#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

if [ -f .env ]; then
  set -a
  # shellcheck disable=SC1091
  source .env
  set +a
fi

SITE_NAME="${SITE_NAME:-akres.localhost}"

docker compose up -d db redis-cache redis-queue
docker compose run --rm configurator
docker compose run --rm create-site
docker compose up -d

docker compose exec backend bash -lc "bench --site ${SITE_NAME} migrate"
docker compose exec backend bash -lc "bench --site ${SITE_NAME} clear-cache"
docker compose restart backend queue-long queue-short scheduler websocket frontend

echo "ERPNext is running at http://localhost:${FRAPPE_PORT:-8080}"
echo "Login: Administrator / ${ADMIN_PASSWORD:-admin}"
