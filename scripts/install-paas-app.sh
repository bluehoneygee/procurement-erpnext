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

SITE_NAME="${SITE_NAME:-testing-paas.localhost}"

docker compose exec backend bash -lc "cd /home/frappe/frappe-bench && sed -i '/^bima_maritime$/d' sites/apps.txt"

for service in backend queue-long queue-short scheduler; do
  docker compose exec "$service" bash -lc "cd /home/frappe/frappe-bench && ./env/bin/pip uninstall -y bima_maritime >/dev/null 2>&1 || true"
  docker compose exec "$service" bash -lc "cd /home/frappe/frappe-bench && ./env/bin/pip install -e apps/paas_client"
done

docker compose exec backend bash -lc "cd /home/frappe/frappe-bench && grep -qx paas_client sites/apps.txt || printf '\npaas_client\n' >> sites/apps.txt"
docker compose exec backend bash -lc "bench --site ${SITE_NAME} list-apps | grep -qx paas_client || bench --site ${SITE_NAME} install-app paas_client"
docker compose exec backend bash -lc "bench --site ${SITE_NAME} migrate"
docker compose exec backend bash -lc "bench --site ${SITE_NAME} clear-cache"
docker compose restart backend queue-long queue-short scheduler websocket frontend

echo "PAAS Client app installed or migrated on ${SITE_NAME}"
