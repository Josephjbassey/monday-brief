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

### 1. Load CrunchCo Dataset into `SC_Data`
```bash
python3 scripts/load_crunchco.py /path/to/sc-developer-contest-setup/dataset
```

### 2. Deploy Cubes, KPIs, Lot REST API, and Humidity Alerts
```bash
export SCO_USER=SuperUser
export SCO_PASSWORD=SYS   # or your configured password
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

---

## Contest Bonuses
- **Own Dataset Extension:** Recorded humidity-by-zone feed ([data/humidity-mock/humidity_readings.csv](data/humidity-mock/humidity_readings.csv)) extending the official CrunchCo dataset without replacing it.
- **Tech Bonus Table:** *Placeholder — to be updated after the Dec 7 tech-bonus announcement.*
