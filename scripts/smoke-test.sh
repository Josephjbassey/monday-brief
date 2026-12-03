#!/usr/bin/env bash
# End-to-end smoke test against running SCO (port 52773) and Workbench (port 3000).
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
set -a
[ -f "${ROOT}/.env" ] && . "${ROOT}/.env"
set +a

SCO_HOST="${SCO_HOST:-localhost}"
SCO_WEB_PORT="${SCO_WEB_PORT:-52773}"
SCO_NAMESPACE="${SCO_NAMESPACE:-SC}"
SCO_USER="${SCO_USER:-SuperUser}"
SCO_PASSWORD="${SCO_PASSWORD:?Set SCO_PASSWORD in .env or environment}"
WORKBENCH_URL="${WORKBENCH_URL:-http://localhost:3000}"

echo "== 1. Workbench /healthz =="
curl -fsS "${WORKBENCH_URL}/healthz" && echo ""

echo "== 2. Task 2 Next-Expiring Lot API (/lot/PART001) =="
curl -fsS -u "${SCO_USER}:${SCO_PASSWORD}" \
  "http://${SCO_HOST}:${SCO_WEB_PORT}/api/${SCO_NAMESPACE}/holidayrush/v1/lot/PART001" | head -c 300 && echo ""

echo "== 3. Business KPIs =="
for k in SupplierOnTimeDelivery ExpiringInventoryPct LateSalesOrdersCount WarehouseHumidityAlert; do
  echo -n "  $k: "
  curl -fsS -u "${SCO_USER}:${SCO_PASSWORD}" \
    "http://${SCO_HOST}:${SCO_WEB_PORT}/api/${SCO_NAMESPACE}/scbi/v1/kpi/values/${k}" && echo ""
done

echo "== 4. Issue Management (/issues) =="
curl -fsS -u "${SCO_USER}:${SCO_PASSWORD}" \
  "http://${SCO_HOST}:${SCO_WEB_PORT}/api/${SCO_NAMESPACE}/scdata/v1/issues" | head -c 300 && echo ""

echo "== 5. Live Monday Brief CLI =="
SCO_PASSWORD="${SCO_PASSWORD}" python3 "${ROOT}/src/monday-brief/cli.py" --live --item PART001
