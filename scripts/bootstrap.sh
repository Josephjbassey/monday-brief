#!/usr/bin/env bash
# Deploy all Holiday Rush artifacts (Embedded Python, REST API, Cubes, KPIs, Humidity feed)
# onto a running SCO instance (default: sco-ce-setup-sco-1 on localhost:52773).
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SCO_HOST="${SCO_HOST:-localhost}"
SCO_WEB_PORT="${SCO_WEB_PORT:-52773}"
SCO_NAMESPACE="${SCO_NAMESPACE:-SC}"
SCO_USER="${SCO_USER:-SuperUser}"
SCO_PASSWORD="${SCO_PASSWORD:?Set SCO_PASSWORD in environment}"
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

classes = {
    "SC.HolidayRush.LotAPI": root / "src/tasks/02-next-expiring-lot/SC.HolidayRush.LotAPI.cls",
    "SC.HolidayRush.HumidityReading": root / "src/tasks/03-humidity-alerts/SC.HolidayRush.HumidityReading.cls",
}
for cube_file in sorted((root / "src/workbench-export/cubes").glob("*.cls")):
    classes[cube_file.stem] = cube_file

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

echo "== 4. Ingest humidity mock, raise issues, and build all 5 cubes =="
printf 'w "Ingested=",##class(SC.HolidayRush.HumidityReading).IngestFromCsv("/external/holidayrush/humidity_readings.csv"),!\nw "Issues=",##class(SC.HolidayRush.HumidityReading).EvaluateIssues(),!\nf c="CrunchCoSupplyShipmentCube","CrunchCoProductInventoryCube","CrunchCoSalesOrderCube","CrunchCoSalesOrderLineCube","CrunchCoHumidityCube" { s sc=##class(%%DeepSee.Utils).%%BuildCube(c,0,0) w c," facts=",##class(%%DeepSee.Utils).%%GetCubeFactCount(c),! }\nh\n' \
  | docker exec -i "${SCO_CONTAINER}" iris session IRIS -U "${SCO_NAMESPACE}" | grep -v "^Node:\|^Instance:\|^$\|^${SCO_NAMESPACE}>"

echo "== 5. Deploy Business KPIs =="
ROOT="${ROOT}" SCO_HOST="${SCO_HOST}" SCO_WEB_PORT="${SCO_WEB_PORT}" SCO_NAMESPACE="${SCO_NAMESPACE}" \
SCO_USER="${SCO_USER}" SCO_PASSWORD="${SCO_PASSWORD}" python3 - <<'EOF'
import base64, json, os, urllib.error, urllib.request
from pathlib import Path

kpis = json.loads((Path(os.environ["ROOT"]) / "src/workbench-export/kpis.json").read_text(encoding="utf-8"))
auth = base64.b64encode(f"{os.environ['SCO_USER']}:{os.environ['SCO_PASSWORD']}".encode()).decode()
headers = {"Authorization": f"Basic {auth}", "Content-Type": "application/json"}
base = f"http://{os.environ['SCO_HOST']}:{os.environ['SCO_WEB_PORT']}/api/{os.environ['SCO_NAMESPACE']}/scbi/v1/kpi/definitions"

for kpi in kpis:
    try:
        urllib.request.urlopen(urllib.request.Request(base, data=json.dumps(kpi).encode(), headers=headers, method="POST")).read()
        print("Created KPI:", kpi["name"])
    except urllib.error.HTTPError as e:
        if e.code == 400 and "already exists" in e.read().decode().lower():
            urllib.request.urlopen(urllib.request.Request(f"{base}/{kpi['name']}", data=json.dumps(kpi).encode(), headers=headers, method="PUT")).read()
            print("Updated KPI:", kpi["name"])
        else:
            raise
EOF

echo "Bootstrap complete."
