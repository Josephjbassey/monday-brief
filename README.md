# monday-brief

**TL;DR:** A Monday-morning operational decision tool for **Sam**, warehouse manager at **CrunchCo Distribution**, built on **InterSystems IRIS + Supply Chain Orchestrator (`intersystems/supplychainorchestrator-community:2026.1-1.7.3`)**, **Embedded Python**, and **SCO Workbench**.

Instead of hunting across separate screens on a Monday morning in December, Sam gets a prioritized **Monday Brief** backed by live SCO Analytics Cubes, Business KPIs, Issue Management, and an Embedded Python FEFO Lot REST API.

---

## Architecture

```mermaid
flowchart LR
  CSV["CrunchCo Dataset (17 CSVs)"] -->|"Workbench Loader (/api/sample-data/load)"| SCDATA["SCO SC_Data Tables"]
  HUM["Recorded Humidity Feed (CSV / mock_weather_server.py)"] -->|"Embedded Python Ingest"| HUMTBL["SC_HolidayRush.HumidityReading"]
  SCDATA --> CUBES["5 DeepSee Cubes (SC.Workbench.Cube.*)"]
  HUMTBL --> CUBES
  CUBES --> KPIS["4 Business KPIs (/api/SC/scbi/v1)"]
  HUMTBL -->|"POST /api/SC/scdata/v1/issues (idempotent)"| ISSUES["SC_Data.Issue (3 open)"]
  SCDATA --> LOTAPI["Task 2 FEFO REST API (/api/SC/holidayrush/v1/lot/:id)"]
  KPIS --> WB["SCO Workbench Dashboard (:3000)"]
  ISSUES --> WB
  CUBES --> WB
  SCDATA --> BRIEF["Monday Brief CLI (cli.py --live)"]
  LOTAPI --> BRIEF
  HUMTBL --> BRIEF
```

---

## Contest Tasks Implemented

| Task | SCO / IRIS Features | Implementation |
|---|---|---|
| **1. Supplier Performance KPI** | Analytics Cube + Business KPI | `CrunchCoSupplyShipmentCube` (`1,777` facts) + `SupplierOnTimeDelivery` KPI (on-time vs. promised `committedTimeOfArrival`, including overdue in-transit shipments: `994/1,689 = 58.9%`) |
| **2. Next-Expiring Lot API** | SCO Inventory + IRIS REST + Embedded Python | `/api/SC/holidayrush/v1/lot/:productId` ([LotAPI.cls](src/cls/SC/HolidayRush/LotAPI.cls), [fefo.py](src/tasks/02-next-expiring-lot/fefo.py)) — skips expired (`<= 2026-12-11`), zero-qty, missing-expiry, and 3-week cutoff (`<= 2027-01-01`) lots |
| **3. Humidity Alerts** | Embedded Python Ingest + Business KPI + Issue Management REST API | Recorded feed ([humidity_readings.csv](data/humidity-mock/humidity_readings.csv) / [mock_weather_server.py](src/tasks/03-humidity-alerts/mock_weather_server.py)) → [HumidityReading.cls](src/cls/SC/HolidayRush/HumidityReading.cls) → `CrunchCoHumidityCube` + `WarehouseHumidityAlert` KPI (`3` current breaches) → idempotent `POST /api/SC/scdata/v1/issues` |
| **4. Warehouse Dashboard & Monday Brief** | Analytics Cubes + Business KPIs + Workbench Dashboard + CLI | 6-tile Workbench Dashboard ([dashboard.json](src/workbench-export/dashboard.json)) deployed by `bootstrap.sh`, covering `% expiring inventory` (`52%`), `# late sales orders` (`11` open/partial), `total revenue by product`, open issues table, plus [Monday Brief CLI](src/monday-brief/cli.py) (`--live` and offline CSV modes) |

---

## Video & Operational Walkthrough

> **Demo Video:** *Recording link TBD (≤5-minute narrated walkthrough of Sam's Monday morning).*

On a Monday morning in December (`2026-12-11` snapshot):
1. Sam runs `python3 src/monday-brief/cli.py --live --item PART001` (or opens the Workbench Dashboard at `http://localhost:3000`).
2. **Humidity Alerts:** Spots 3 active storm breaches (`ZONE-DOCK` 71.2%, `ZONE-COOKIES` 67.5%, `ZONE-CANDY` 61.3%) raised in SCO Issue Management.
3. **Supplier Performance:** Reviews on-time delivery against promised (`CommittedDeliveryDate`, including overdue in-transit shipments) by supplier (`58.9%` overall).
4. **Expiring Stock & FEFO Pick:** Sees `51.7%` (`62/120` lots) expired or within the 3-week cutoff, and queries `/api/SC/holidayrush/v1/lot/PART001` to pick the oldest good lot (`179458b8-4e8d-4c9a-9d5d-e45fe68c8012`, expiring `2028-01-14`).
5. **Warehouse Health:** Tracks `11` late `Open`/`PartialShip` sales orders and top-revenue holiday baskets (`PROD007` at `$79,641.15 USD`).

---

## Quick Start (Clean Clone)

### Prerequisites
- Docker + Docker Compose
- Python 3.10+

### 1. Clone Both Repos & Start SCO + Workbench
```bash
git clone https://github.com/isc-chlangle/sc-developer-contest-setup.git
git clone https://github.com/Josephjbassey/monday-brief.git
cd sc-developer-contest-setup
./setup.sh
```
- **Linux permissions note:** If the `sco` container fails on `./external`, run `chown -R 51773:51773 sco-ce-setup/external` and restart with `docker compose -f sco-ce-setup/docker-compose.yml restart`.
- **CE password note:** If `http://localhost:52773` returns `401`, run `do ##class(Security.Users).UnExpireUserPasswords("*")` in `%SYS`.
- SCO Management Portal: `http://localhost:52773/csp/sys/%25CSP.Portal.Home.zen?$NAMESPACE=SC`
- SCO Workbench: `http://localhost:3000`

### 2. Configure `.env` & Load CrunchCo Dataset
```bash
cd ../monday-brief
cp .env.example .env
# Edit .env and set SCO_PASSWORD='CHANGE_ME' to your SCO password
python3 scripts/load_crunchco.py ../sc-developer-contest-setup/dataset
```

### 3. Deploy Cubes, KPIs, Lot REST API, Humidity Alerts & Dashboard
```bash
chmod +x scripts/bootstrap.sh scripts/smoke-test.sh
./scripts/bootstrap.sh
```
*(Note: IPM/ZPM is not pre-installed in the `2026.1-1.7.3` CE image, so `./scripts/bootstrap.sh` is the supported setup path. On an IPM-enabled instance, you can also run `zpm "load /path/to/monday-brief"` in namespace `SC` and then `./scripts/bootstrap.sh` for Business KPIs, issues, and the dashboard.)*

### 4. Verify End-to-End & Run Sam's Monday Brief
```bash
# Unit tests (offline FEFO + boundary cases + Monday Brief)
python3 -m unittest discover -s tests -v

# Live smoke test against SCO + Workbench
./scripts/smoke-test.sh

# Run Monday Brief directly against live SCO (reads .env automatically)
python3 src/monday-brief/cli.py --live --item PART001
```

---

## REST API Reference (Task 2)
Base URL: `http://localhost:52773/api/SC/holidayrush/v1` (HTTP Basic Auth)
- `GET /health` → `{"status":"ok","service":"holidayrush-lot-api"}`
- `GET /lot/:productId?locationId=LOC-WARE-001` → Returns `200` with next eligible FEFO lot + skipped counts (`expired`, `expiringWithin3Weeks`, `zeroQuantity`, `noExpiry`), or `404` if none available.

---

## Troubleshooting
- **`401 Unauthorized` on `52773`:** Verify `SCO_USER='SuperUser'` and `SCO_PASSWORD` in `.env`, or run `UnExpireUserPasswords("*")` in `%SYS`.
- **`webgateway` returns `502`/`503` after cold boot:** Run `docker restart webgateway` once the SCO container shows `(healthy)`.

---

## Optional: External HTTP Humidity Feed Demo
Instead of reading the local CSV file directly, you can run the zero-dependency mock weather server on the host and pull from IRIS via `IngestFromUrl`:
```bash
python3 src/tasks/03-humidity-alerts/mock_weather_server.py
# Inside IRIS namespace SC:
#   w ##class(SC.HolidayRush.HumidityReading).IngestFromUrl("http://host.docker.internal:8765/humidity")
```

---

## Project Layout
- `src/cls/SC/HolidayRush/` — `LotAPI.cls`, `HumidityReading.cls` (IPM `<SourcesRoot>src/cls</SourcesRoot>`)
- `src/cls/SC/Workbench/Cube/` — 5 DeepSee cube `.cls` definitions
- `src/tasks/02-next-expiring-lot/` — Embedded Python FEFO core (`fefo.py`) & IRIS SQL adapter (`iris_adapter.py`)
- `src/tasks/03-humidity-alerts/` — Optional external HTTP mock weather server (`mock_weather_server.py`)
- `src/workbench-export/` — Exported `kpis.json` and `dashboard.json`
- `src/monday-brief/` — Monday Brief aggregator, live SCO loader, offline CSV loader, and CLI
- `data/humidity-mock/` — Recorded mock humidity-by-zone feed extending `dataset/`
- `scripts/` — `load_crunchco.py`, `bootstrap.sh`, and `smoke-test.sh`
- `tests/` — Unit tests (`unittest`)
- `module.xml` — InterSystems IPM/ZPM package definition

---

## Bonus Table

| Bonus | Status | Notes |
|---|---|---|
| **Own Dataset Extension** | Implemented | [data/humidity-mock/humidity_readings.csv](data/humidity-mock/humidity_readings.csv) extends `dataset/` without replacing it |
| **Embedded Python** | Implemented | [fefo.py](src/tasks/02-next-expiring-lot/fefo.py), [iris_adapter.py](src/tasks/02-next-expiring-lot/iris_adapter.py), and Embedded Python methods in `.cls` |
| **IPM / ZPM Package (`module.xml`)** | Added | [module.xml](module.xml) |
| **Demo Video (≤5 min)** | Pending | Narrated walkthrough of Sam's Monday morning |
| **Tech Bonus Points** | Pending | *To be updated after the Dec 7 tech-bonus announcement* |
