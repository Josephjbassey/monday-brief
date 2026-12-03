#!/usr/bin/env bash
# Deploy all Holiday Rush artifacts (Embedded Python, REST API, Cubes, KPIs,
# Humidity feed, and Workbench Dashboard) onto a running SCO + Workbench instance.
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
WORKBENCH_URL="${WORKBENCH_URL%/}"

if [[ -z "${SCO_CONTAINER:-}" ]]; then
  SCO_CONTAINER="$(docker ps --filter "ancestor=containers.intersystems.com/intersystems/supplychainorchestrator-community:2026.1-1.7.3" --format '{{.Names}}' | head -n 1)"
fi
if [[ -z "${SCO_CONTAINER}" ]]; then
  echo "Error: no running SCO container found. Start SCO or set SCO_CONTAINER." >&2
  exit 1
fi

echo "== 1. Copy Embedded Python modules & mock humidity CSV into ${SCO_CONTAINER} =="
docker exec "${SCO_CONTAINER}" mkdir -p /external/holidayrush/python/next_expiring_lot
docker cp "${ROOT}/src/tasks/02-next-expiring-lot/fefo.py" "${SCO_CONTAINER}:/external/holidayrush/python/next_expiring_lot/fefo.py"
docker cp "${ROOT}/src/tasks/02-next-expiring-lot/iris_adapter.py" "${SCO_CONTAINER}:/external/holidayrush/python/next_expiring_lot/iris_adapter.py"
docker exec "${SCO_CONTAINER}" touch /external/holidayrush/python/next_expiring_lot/__init__.py
docker cp "${ROOT}/data/humidity-mock/humidity_readings.csv" "${SCO_CONTAINER}:/external/holidayrush/humidity_readings.csv"

echo "== 2. Upload & compile ObjectScript classes + Cubes via Atelier REST API =="
ROOT="${ROOT}" SCO_HOST="${SCO_HOST}" SCO_WEB_PORT="${SCO_WEB_PORT}" SCO_NAMESPACE="${SCO_NAMESPACE}" \
SCO_USER="${SCO_USER}" SCO_PASSWORD="${SCO_PASSWORD}" python3 - <<'EOF'
import base64, json, os, urllib.request
from pathlib import Path

root = Path(os.environ["ROOT"])
auth = base64.b64encode(f"{os.environ['SCO_USER']}:{os.environ['SCO_PASSWORD']}".encode()).decode()
headers = {"Authorization": f"Basic {auth}", "Content-Type": "application/json"}
base = f"http://{os.environ['SCO_HOST']}:{os.environ['SCO_WEB_PORT']}/api/atelier/v1/{os.environ['SCO_NAMESPACE']}"

cls_root = root / "src" / "cls"
classes = {}
for cls_file in sorted(cls_root.rglob("*.cls")):
    rel = cls_file.relative_to(cls_root).with_suffix("")
    cls_name = ".".join(rel.parts)
    classes[cls_name] = cls_file

for name, path in classes.items():
    lines = path.read_text(encoding="utf-8").splitlines()
    req = urllib.request.Request(
        f"{base}/doc/{name}.cls?ignoreConflict=1",
        data=json.dumps({"enc": False, "content": lines}).encode(),
        headers=headers,
        method="PUT",
    )
    urllib.request.urlopen(req).read()

compile_req = urllib.request.Request(
    f"{base}/action/compile",
    data=json.dumps([f"{n}.cls" for n in classes]).encode(),
    headers=headers,
    method="POST",
)
res = json.loads(urllib.request.urlopen(compile_req).read().decode())
errors = res.get("status", {}).get("errors", [])
if errors:
    raise SystemExit(f"Compile errors: {errors}")
print(f"Compiled {len(classes)} classes cleanly.")
EOF

echo "== 3. Register /api/${SCO_NAMESPACE}/holidayrush/v1 web app =="
printf 's app="/api/%s/holidayrush/v1",p("NameSpace")="%s",p("DispatchClass")="SC.HolidayRush.LotAPI",p("AutheEnabled")=32,p("Enabled")=1,p("Type")=2,p("CSPZENEnabled")=1,p("InbndRESTEnabled")=1 i ##class(Security.Applications).Exists(app) { s sc=##class(Security.Applications).Modify(app,.p) } else { s sc=##class(Security.Applications).Create(app,.p) } w $S(sc:"WEBAPP OK",1:$SYSTEM.Status.GetErrorText(sc)),!\nh\n' "${SCO_NAMESPACE}" "${SCO_NAMESPACE}" \
  | docker exec -i "${SCO_CONTAINER}" iris session IRIS -U %SYS | tail -n 5

echo "== 4. Ingest humidity mock and build all 5 cubes =="
printf 'w "Ingested=",##class(SC.HolidayRush.HumidityReading).IngestFromCsv("/external/holidayrush/humidity_readings.csv"),!\nf c="CrunchCoSupplyShipmentCube","CrunchCoProductInventoryCube","CrunchCoSalesOrderCube","CrunchCoSalesOrderLineCube","CrunchCoHumidityCube" { s sc=##class(%%DeepSee.Utils).%%BuildCube(c,0,0) w c," facts=",##class(%%DeepSee.Utils).%%GetCubeFactCount(c),! }\nh\n' \
  | docker exec -i "${SCO_CONTAINER}" iris session IRIS -U "${SCO_NAMESPACE}" | grep -v "^Node:\|^Instance:\|^$\|^${SCO_NAMESPACE}>"

echo "== 5. Raise idempotent humidity issues via SCO Issue REST API & deploy Business KPIs =="
ROOT="${ROOT}" SCO_HOST="${SCO_HOST}" SCO_WEB_PORT="${SCO_WEB_PORT}" SCO_NAMESPACE="${SCO_NAMESPACE}" \
SCO_USER="${SCO_USER}" SCO_PASSWORD="${SCO_PASSWORD}" python3 - <<'EOF'
import base64, json, os, urllib.error, urllib.request
from pathlib import Path

auth = base64.b64encode(f"{os.environ['SCO_USER']}:{os.environ['SCO_PASSWORD']}".encode()).decode()
headers = {"Authorization": f"Basic {auth}", "Content-Type": "application/json"}
base_api = f"http://{os.environ['SCO_HOST']}:{os.environ['SCO_WEB_PORT']}/api"
ns = os.environ["SCO_NAMESPACE"]

# Query latest humidity breaches via Atelier SQL
q_req = urllib.request.Request(
    f"{base_api}/atelier/v1/{ns}/action/query",
    data=json.dumps({
        "query": "SELECT uid, locationId, zoneId, zoneName, readingTimestamp, relativeHumidityPct, thresholdPct "
                 "FROM SC_HolidayRush.HumidityReading WHERE isLatest = 1 AND isBreach = 1",
        "parameters": [],
    }).encode("utf-8"),
    headers=headers,
    method="POST",
)
breaches = json.loads(urllib.request.urlopen(q_req).read().decode()).get("result", {}).get("content", [])
issues_url = f"{base_api}/{ns}/scdata/v1/issues"
created = 0
for r in breaches:
    breach_day = str(r["readingTimestamp"])[:10]
    issue_uid = f"HUM-ISSUE-{r['locationId']}-{r['zoneId']}-{breach_day}"
    # Check if issue already exists (open or closed) — never reopen closed issues
    try:
        urllib.request.urlopen(urllib.request.Request(f"{issues_url}/{issue_uid}", headers=headers, method="GET")).read()
        continue
    except urllib.error.HTTPError as e:
        if e.code != 404:
            raise
    body = {
        "uid": issue_uid,
        "description": f"High humidity in {r['zoneName']} ({r['zoneId']}) at {r['locationId']}: "
                       f"{float(r['relativeHumidityPct']):.1f}% RH exceeds {float(r['thresholdPct']):.1f}% threshold.",
        "severity": 1,
        "urgency": 1,
        "status": "open",
        "triggerType": "KPI",
        "triggerObjectId": "WarehouseHumidityAlert",
        "impactedObjectType": "Location",
        "impactedObjectId": r["locationId"],
        "issueCategory": "Humidity",
        "source": "WarehouseHumidityAlert",
        "issueData": json.dumps(r),
    }
    try:
        with urllib.request.urlopen(urllib.request.Request(issues_url, data=json.dumps(body).encode("utf-8"), headers=headers, method="POST")) as resp:
            if resp.status in (200, 201):
                created += 1
    except urllib.error.HTTPError as e:
        if e.code != 409:
            raise
print(f"IssuesCreated={created}")

kpis = json.loads((Path(os.environ["ROOT"]) / "src/workbench-export/kpis.json").read_text(encoding="utf-8"))
kpi_base = f"{base_api}/{ns}/scbi/v1/kpi/definitions"

for kpi in kpis:
    try:
        urllib.request.urlopen(urllib.request.Request(kpi_base, data=json.dumps(kpi).encode(), headers=headers, method="POST")).read()
        print("Created KPI:", kpi["name"])
    except urllib.error.HTTPError as e:
        if e.code == 400 and "already exists" in e.read().decode().lower():
            urllib.request.urlopen(urllib.request.Request(f"{kpi_base}/{kpi['name']}", data=json.dumps(kpi).encode(), headers=headers, method="PUT")).read()
            print("Updated KPI:", kpi["name"])
        else:
            raise
EOF

echo "== 6. Deploy Workbench Dashboard =="
if [[ -z "${WORKBENCH_API_TOKEN:-}" ]]; then
  WB_CONTAINER="$(docker ps --filter "publish=3000" --format '{{.Names}}' | head -n 1)"
  if [[ -n "${WB_CONTAINER}" ]]; then
    WORKBENCH_API_TOKEN="$(docker logs "${WB_CONTAINER}" 2>&1 | sed -n 's/.*ephemeral API token for this run: //p' | tail -n 1)"
  fi
fi
if [[ -n "${WORKBENCH_API_TOKEN:-}" ]]; then
  ROOT="${ROOT}" WORKBENCH_URL="${WORKBENCH_URL}" WORKBENCH_API_TOKEN="${WORKBENCH_API_TOKEN}" python3 - <<'EOF'
import json, os, urllib.request
from pathlib import Path

raw = json.loads((Path(os.environ["ROOT"]) / "src/workbench-export/dashboard.json").read_text(encoding="utf-8"))
config = raw.get("config", raw)
req = urllib.request.Request(
    f"{os.environ['WORKBENCH_URL']}/api/dashboard/layout",
    data=json.dumps({"config": config}).encode("utf-8"),
    headers={"Authorization": f"Bearer {os.environ['WORKBENCH_API_TOKEN']}", "Content-Type": "application/json"},
    method="PUT",
)
with urllib.request.urlopen(req) as resp:
    print("Dashboard PUT:", resp.status)
EOF
else
  echo "Warning: WORKBENCH_API_TOKEN not found; skipping dashboard PUT." >&2
fi

echo "Bootstrap complete."
