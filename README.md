# monday-brief

**TL;DR:** A Monday-morning operational decision tool for **Sam**, warehouse manager at **CrunchCo Distribution**, built on **InterSystems IRIS + Supply Chain Orchestrator (`intersystems/supplychainorchestrator-community:2026.1-1.7.3`)**, **Embedded Python**, and **SCO Workbench**.

Instead of hunting across separate screens on a Monday morning in December, Sam gets a prioritized **Monday Brief** backed by live SCO Analytics Cubes, Business KPIs, Issue Management, and an Embedded Python FEFO Lot REST API.

---

## Contest Tasks Implemented

| Task | SCO / IRIS Features | Implementation |
|---|---|---|
| **1. Supplier Performance KPI** | Analytics Cube + Business KPI | `CrunchCoSupplyShipmentCube` (`1,777` facts) + `SupplierOnTimeDelivery` KPI (`83%` overall; flags `SUP-0005` at `59.6%` and `SUP-0002` at `63.7%`) |
| **2. Next-Expiring Lot API** | SCO Inventory + IRIS REST + Embedded Python | `/api/SC/holidayrush/v1/lot/:productId` ([SC.HolidayRush.LotAPI.cls](src/tasks/02-next-expiring-lot/SC.HolidayRush.LotAPI.cls), [fefo.py](src/tasks/02-next-expiring-lot/fefo.py)) — skips expired (`<= 2026-12-11`), zero-qty, and 3-week cutoff (`<= 2027-01-01`) lots |
| **3. Humidity Alerts** | Data Integration + Business KPI + Issue Management | Recorded mock feed ([humidity_readings.csv](data/humidity-mock/humidity_readings.csv)) extending `dataset/` → [SC.HolidayRush.HumidityReading.cls](src/tasks/03-humidity-alerts/SC.HolidayRush.HumidityReading.cls) → `CrunchCoHumidityCube` + `WarehouseHumidityAlert` KPI → raises `3` open issues in `SC_Data.Issue` |
| **4. Warehouse Dashboard & Monday Brief** | Analytics Cubes + Business KPIs + Workbench Dashboard + CLI | 5-tile Workbench Dashboard ([dashboard.json](src/workbench-export/dashboard.json)) covering `% expiring inventory` (`52%`), `# late sales orders` (`89`), `total revenue by product`, plus [Monday Brief CLI](src/monday-brief/cli.py) (`--live` and offline CSV modes) |

---

## Video & Operational Walkthrough

> **Demo Video:** *Recording link TBD (≤5-minute narrated walkthrough of Sam's Monday morning).*

On a Monday morning in December (`2026-12-11` snapshot):
1. Sam runs `python3 src/monday-brief/cli.py --live --item PART001` (or opens the Workbench Dashboard at `http://localhost:3000`).
2. **Humidity Alerts:** Spots 3 active storm breaches (`ZONE-DOCK` 71.2%, `ZONE-COOKIES` 67.5%, `ZONE-CANDY` 61.3%) raised in SCO Issue Management.
3. **Supplier Performance:** Identifies `Prairie Crunch Snacks` (`59.6%` OTD) and `Golden Oven Bakery` (`63.7%` OTD) as the chronic late suppliers blocking basket assembly.
4. **Expiring Stock & FEFO Pick:** Sees `51.7%` (`62/120` lots) expired or within the 3-week cutoff, and queries `/api/SC/holidayrush/v1/lot/PART001` to pick the oldest good lot (`179458b8-4e8d-4c9a-9d5d-e45fe68c8012`, expiring `2028-01-14`).
5. **Warehouse Health:** Tracks `89` late open sales orders and top-revenue holiday baskets (`PROD007` at `$79,641.15 USD`).

---

## Quick Start (Clean Clone)

### Prerequisites
- Docker + Docker Compose
- Python 3.10+
- Official starter cloned alongside this repo:
  ```bash
  git clone https://github.com/isc-chlangle/sc-developer-contest-setup.git
  cd sc-developer-contest-setup
  ./setup.sh
  ```
  *(SCO Management Portal: `http://localhost:52773/csp/sys/%25CSP.Portal.Home.zen?$NAMESPACE=SC`, Workbench: `http://localhost:3000`.)*

### 1. Load CrunchCo Dataset into `SC_Data` (via Official Workbench Loader)
```bash
python3 scripts/load_crunchco.py ../sc-developer-contest-setup/dataset
```

### 2. Deploy Cubes, KPIs, Lot REST API, and Humidity Alerts
```bash
export SCO_USER=SuperUser
export SCO_PASSWORD=CHANGE_ME
chmod +x scripts/bootstrap.sh scripts/smoke-test.sh
./scripts/bootstrap.sh
```

### 3. Verify End-to-End & Run Sam's Monday Brief
```bash
# Unit tests (offline FEFO + Monday Brief + official CSV validation)
python3 -m unittest discover -s tests -v

# Live smoke test against SCO + Workbench
./scripts/smoke-test.sh

# Run Monday Brief directly against live SCO
python3 src/monday-brief/cli.py --live --item PART001
```

---

## Project Layout
- `src/tasks/01-supplier-kpi/` — Task 1 KPI spec
- `src/tasks/02-next-expiring-lot/` — Embedded Python FEFO core, IRIS adapter, and `%CSP.REST` dispatch class
- `src/tasks/03-humidity-alerts/` — Persistent `HumidityReading` class, CSV ingestor, and issue evaluator
- `src/tasks/04-warehouse-dashboard/` — Task 4 dashboard spec
- `src/workbench-export/` — Exported `.cls` cubes, `kpis.json`, and `dashboard.json`
- `src/monday-brief/` — Monday Brief aggregator, live SCO loader, offline CSV loader, and CLI
- `data/humidity-mock/` — Recorded mock humidity-by-zone feed extending `dataset/`
- `scripts/` — `load_crunchco.py`, `bootstrap.sh`, and `smoke-test.sh`
- `tests/` — Unit tests (`unittest`)
- `module.xml` — InterSystems IPM/ZPM package definition
- `docker-compose.yml` — SCO Community Edition + WebGateway service definition

---

## Bonus Table

| Bonus | Status | Notes |
|---|---|---|
| **Own Dataset Extension** | Implemented | [data/humidity-mock/humidity_readings.csv](data/humidity-mock/humidity_readings.csv) extends `dataset/` without replacing it |
| **Embedded Python** | Implemented | [fefo.py](src/tasks/02-next-expiring-lot/fefo.py), [iris_adapter.py](src/tasks/02-next-expiring-lot/iris_adapter.py), and Embedded Python methods in `.cls` |
| **IPM / ZPM Package (`module.xml`)** | Added | [module.xml](module.xml) |
| **Docker** | Added | [docker-compose.yml](docker-compose.yml) using `supplychainorchestrator-community:2026.1-1.7.3` |
| **Demo Video (≤5 min)** | Pending | Narrated walkthrough of Sam's Monday morning |
| **Tech Bonus Points** | Pending | *To be updated after the Dec 7 tech-bonus announcement* |
