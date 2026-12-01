# Research: InterSystems Holiday Rush Supply Chain (CrunchCo)

> **Status:** Pre-Gate 0 research (conducted from official repositories in a temporary directory; **not** executed against a running SCO container yet).
> **Note on dataset:** We start from the official `dataset/` in `sc-developer-contest-setup` and may later add our own humidity-by-zone data (`data/humidity-mock/`) that **extends** it, not replaces it.

---

## 1. Official Contest Setup & Scenario

Source: [`isc-chlangle/sc-developer-contest-setup`](https://github.com/isc-chlangle/sc-developer-contest-setup) (`README.md`, `CONTEST_DESCRIPTION.md`, `setup.sh`)

- **Persona & Mission:** Sam, warehouse manager at **CrunchCo Distribution** (holiday gift baskets: cookies, candy canes, chocolates, gingerbread, roasted nuts, peppermint bark). Judges ask: *"Would Sam use this on a Monday morning in December?"*
- **Data Snapshot:** "Today" is **Friday, December 11, 2026**. Data covers **November 20, 2026 – January 31, 2027** (actuals up to Dec 11; open orders and demand forecast after Dec 11).
- **What `setup.sh` does:**
  1. Clones [`intersystems-community/sco-community-setup-example`](https://github.com/intersystems-community/sco-community-setup-example) into `sco-ce-setup/` and runs `docker compose -f sco-ce-setup/docker-compose.yml up -d` (ports `52773` web/SMP and `1972` superserver).
  2. Clones [`intersystems-community/sco-workbench`](https://github.com/intersystems-community/sco-workbench) into `sco-workbench/`, copies `.env.example` to `.env` if absent.
  3. Default mode starts Workbench in Docker at `http://localhost:3000`. `--dev` mode configures `SCO_HOST=localhost`, `SQLITE_PATH=./data/workbench.sqlite`, `JDBC_LIB_DIR`, checks Node 22 (`.nvmrc`), runs `npm install`, and runs at `http://localhost:4300` via `npm run dev`.
  4. **Does NOT load CSVs:** `setup.sh` ends with `echo "Load the challenge data from dataset folder."`
- **`.gitignore`:** The contest setup repo's `.gitignore` ignores `sco-workbench/`, `sco-ce-setup/`, `.DS_Store`, `__pycache__/`.

---

## 2. SCO Community Edition Setup & Loading CSVs into `SC_Data`

Sources:
- [`intersystems-community/sco-community-setup-example`](https://github.com/intersystems-community/sco-community-setup-example) (`docker-compose.yml`, `README.md`)
- [`intersystems-community/sco-workbench`](https://github.com/intersystems-community/sco-workbench) (`backend/src/iris/sc-data-load-ops.ts`, `backend/src/util/sc-data-mapping.ts`, `backend/src/util/sample-data.ts`)

### Docker Compose & Persistence
- `sco` service uses `containers.intersystems.com/intersystems/supplychainorchestrator-community:2026.1-1.7.3`, exposes `1972:1972`, mounts `./external:/external`, and sets `ISC_DATA_DIRECTORY=/external/dur`.
- `webgateway` service uses `containers.intersystems.com/intersystems/webgateway:2026.1`, exposes `52773:80`, and mounts `./webgateway:/webgateway-shared` with `ISC_DATA_DIRECTORY=/webgateway-shared/durable`.
- **UID `51773` handling:** **Unverified** in `sco-community-setup-example` (neither `README.md` nor `docker-compose.yml` mentions uid `51773`). Must be verified on Daytona when starting the container (whether `./external` requires `chown` to the container's IRIS user).

### How CSVs Load into `SC_Data`
- `SC_Data` tables already exist as part of the installed SCO data model (with `uid` as `PRIMARY KEY` and `FOREIGN KEY` constraints).
- In `sco-workbench`, the **Load sample data** feature (`backend/src/iris/sc-data-load-ops.ts` + `backend/src/util/sc-data-mapping.ts`):
  1. Resolves each CSV filename to an `SC_Data` table via `INFORMATION_SCHEMA.TABLES` (`resolveScDataTable`).
  2. Topologically sorts CSVs by foreign key dependencies (`orderSampleCsvFiles`) so parent tables load before child tables.
  3. Maps CSV headers to `INFORMATION_SCHEMA.COLUMNS` (`uid` aliased from `UID` or `ID`), coerces boolean values (`Yes`/`No` -> `1`/`0`), drops duplicate `uid`s and orphan FK rows, stages the rewritten CSV inside the IRIS container (`putFileToIris`), and executes SQL `LOAD DATA FROM FILE` via the Atelier `/action/query` endpoint.
- **Note for CrunchCo `dataset/`:** `sco-workbench` reads sample datasets from `SAMPLE_DATA_DIR` (default `SampleData/`). Pointing Workbench or a loader script at `dataset/` (or using `LOAD DATA` directly) is how CrunchCo CSVs enter `SC_Data`.

---

## 3. SCO Workbench: Cubes, Business KPIs, Dashboards, Issues & Code Export

Sources: [`intersystems-community/sco-workbench`](https://github.com/intersystems-community/sco-workbench) (`README.md`, `backend/src/cube/cube-generator.ts`, `backend/src/iris/atelier-client.ts`, `backend/src/iris/cube-ops.ts`, `backend/src/iris/kpi-rest-client.ts`, `backend/src/kpi/kpi-definition.model.ts`, `backend/src/iris/issue-rest-client.ts`, `backend/src/dashboard/dashboard-config.ts`, `backend/src/db/dashboards.ts`, `backend/src/integration/integration-generator.ts`)

| Artifact | How It Is Defined in SCO / Workbench | How to Export as Code in Our Repo |
|---|---|---|
| **Analytics Cubes** | ObjectScript `.cls` classes in package `SC.Workbench.Cube.<CubeName>` (extending `%DeepSee.CubeDefinition`). Imported/compiled via Atelier REST API (`/api/atelier/v1/{ns}/doc/{Class}.cls`, `/action/compile`) and populated via Native SDK `%DeepSee.Utils.%BuildCube(cubeName, 0, 1)`. | Export `.cls` source via `GET /api/atelier/v1/{ns}/doc/{Class}.cls` into `src/workbench-export/`. |
| **Business KPIs** | JSON (`SC.Core.Analytics.KPI.KpiDefinition` + `DeepseeKpiSpec` with `cube`, `kpiMeasure`, `valueType: 'raw' \| 'percentage'`, `kpiConditions`, `baseConditions`, `kpiDimensions`, plus `watchingThreshold`, `warningThreshold`, `issueKpi`, `defaultIssueSeverity`, `analysisService`). Managed via `/api/{ns}/scbi/v1/kpi/definitions`. | Export JSON via `GET /api/{ns}/scbi/v1/kpi/definitions` into `src/workbench-export/`. |
| **Issues** | Raised by Business KPIs when `issueKpi: true` and thresholds are crossed. Read via `/api/{ns}/scdata/v1/issues` and `/api/{ns}/scdata/v1/issues/{uid}` (`SC.Core.API.Data.IssueApiImpl`). | Query via REST API or SQL; configuration lives in the KPI definition. |
| **Dashboards** | Stored in Workbench's SQLite DB (`dashboards` table) as `DashboardConfig` JSON (`schemaVersion: 1`, `tiles` array of `table` or `chart` tiles referencing cubes or KPIs). | Export dashboard layout JSON (via Workbench `/api/dashboard/layout` or SQLite) into `src/workbench-export/`. |
| **Data Integration** | Workbench generates 4 `.cls` files (`Request`, `DTL`, `BP`, `BS`) under `SC.Workbench.Integration<id>.*` and registers disabled hosts on the production. | Export `.cls` files via Atelier REST API into `src/workbench-export/`. |

---

## 4. Dataset-to-Task Mapping

Source: [`isc-chlangle/sc-developer-contest-setup/dataset/`](https://github.com/isc-chlangle/sc-developer-contest-setup/tree/main/dataset)

All 17 official CSVs inspected:
- `BOM.csv` (40 lines): `bomid,ProductId,ItemId,Parent Item Id,Quantity,Unit of Measure,Is Alternate,SubstituteFor`
- `carriers.csv` (4 lines): `ID,Name,Type,Status`
- `customers.csv` (11 lines): `ID,Name,Type,Status,PrimaryLocation`
- `demandPlan.csv` (39 lines): `ID,Product,Location,StartDate,PeriodLength,Quantity,QuantityUOM`
- `inventoryThresholds.csv` (25 lines): `id,LocationId,ProductId,UpperThreshold,LowerThreshold`
- `locations.csv` (18 lines): `ID,Name,Type,Status,Street,City,State,Country,Zip,Coordinates`
- `productInventory.csv` (121 lines): `id,LocationId,ProductId,Quantity,UoM,ExpirationDate`
- `products.csv` (25 lines): `ID,Name,Type,Brand,Category,Family,ImageUrl`
- `purchaseOrderLines.csv` (2975 lines): `ID,OrderId,lineNumber,ProductId,Quantity,UoM,Status,Value,Currency`
- `purchaseOrders.csv` (1511 lines): `ID,SupplierId,Status,PlacedDate,ShipTo,OrderValue,ValueCurrency,RequestShipDate,RequestedDeliveryDate`
- `salesOrderLines.csv` (7162 lines): `ID,OrderId,lineNumber,ProductId,Quantity,UoM,Status,Value,Currency`
- `salesOrders.csv` (3621 lines): `ID,CustomerId,Status,Type,PlacedDate,ShipTo,OrderValue,ValueCurrency,RequestShipDate,RequestedDeliveryDate,CommittedShipDate,CommittedDeliveryDate`
- `salesShipmentLines.csv` (6626 lines): `ID,ShipmentId,lineNumber,OrderLineId,OrderId,OrderLineNumber,ProductId,Quantity,UoM`
- `salesShipments.csv` (4205 lines): `ID,CustomerId,Status,CarrierID,OriginId,DestinationId,ShipDate,ETA,DeliveryDate,RequestedDeliveryDate,CommittedDeliveryDate,TransportMode,LatestCoordinate`
- `suppliers.csv` (7 lines): `ID,Name,Type,Status,PrimaryLocation`
- `supplyShipmentLines.csv` (2787 lines): `ID,ShipmentId,lineNumber,OrderLineId,OrderId,OrderLineNumber,ProductId,Quantity,UoM`
- `supplyShipments.csv` (1778 lines): `ID,SupplierId,Status,CarrierID,OriginId,DestinationId,ShipDate,ETA,DeliveryDate,RequestedDeliveryDate,CommittedDeliveryDate,TransportMode,LatestCoordinate`

### Task 1: Supplier Performance KPI
- **Files & Columns:**
  - `suppliers.csv`: `ID`, `Name`, `Type`, `Status`
  - `purchaseOrders.csv`: `ID`, `SupplierId`, `Status` (`Closed`, `Open`, `FullShip`, `PartialShip`), `PlacedDate`, `RequestShipDate`, `RequestedDeliveryDate`
  - `supplyShipments.csv`: `ID`, `SupplierId`, `Status` (`Delivered`, `Shipped`), `ShipDate`, `ETA`, `DeliveryDate`, `RequestedDeliveryDate`, `CommittedDeliveryDate`
  - `supplyShipmentLines.csv` / `purchaseOrderLines.csv`: `OrderId`, `OrderLineId`, `ProductId`, `Quantity` (for line/order-level joins if needed)
- **KPI Logic:** Percentage or count of on-time deliveries by supplier (e.g., `DeliveryDate <= RequestedDeliveryDate` or `CommittedDeliveryDate` on `supplyShipments`), exposed as a Cube + Business KPI (`kpiDimensions` by supplier).

### Task 2: Next-Expiring Lot API
- **Files & Columns:**
  - `productInventory.csv`: `id` (lot/inventory record ID), `LocationId` (`LOC-WARE-001`), `ProductId` (`PART*`, 120 rows), `Quantity`, `UoM`, `ExpirationDate`
  - `products.csv`: `ID`, `Name`, `Type`, `Brand`, `Category`, `Family`
  - `locations.csv`: `ID`, `Name`, `Type`
- **Observed Data Facts (as of "today" `2026-12-11`, 3-week cutoff = `2027-01-01`):**
  - 8 lots have `ExpirationDate <= 2026-12-11` (already expired).
  - 51 lots expire between `2026-12-11` and `2027-01-01` (within 3 weeks — skip).
  - Remaining 61 lots expire after `2027-01-01` (eligible FEFO stock).
  - Note: `productInventory.csv` tracks `PART*` items (components used in `BOM.csv` for `PROD*` baskets).

### Task 3: Humidity Alerts
- **Gap:** No humidity CSV exists in `dataset/`.
- **Plan:** Add a recorded mock humidity feed in `data/humidity-mock/` (extending `dataset/`, targeting `LOC-WARE-001` — Harrisburg, PA, `17111`, `40.264070, -76.795410` — and/or warehouse zones).
- **SCO Flow:**
  1. **Data Integration** (`SC.Workbench.Integration*` or custom BS/DTL/BP) ingests humidity readings into an SCO class/table.
  2. **Business KPI** (`issueKpi: true`, `watchingThreshold` / `warningThreshold`, `defaultIssueSeverity`) evaluates humidity against threshold.
  3. **Issue Management** (`/api/{ns}/scdata/v1/issues`) surfaces the raised issue when humidity exceeds threshold.

### Task 4: Warehouse Dashboard
- **Metrics & Sources:**
  - `% expiring inventory`: `productInventory.csv` (`Quantity`, `ExpirationDate` relative to `2026-12-11` / `2027-01-01`).
  - `# late sales orders`: `salesOrders.csv` (`ID`, `Status`, `RequestedDeliveryDate`, `CommittedDeliveryDate`) + `salesShipments.csv` (`DeliveryDate`, `ETA`, `Status`).
  - `total revenue by product`: `salesOrderLines.csv` (`ProductId`, `Quantity`, `Value`, `Currency`) + `products.csv` (`ID`, `Name`, `Category`, `Family`).
  - Plus Tasks 1–3 tiles/alerts and the **Monday Brief** view.

---

## 5. Community Edition (CE) Gotchas Verified from Repos

1. **`external/` persistence:** `sco-community-setup-example/docker-compose.yml` binds `./external:/external` and sets `ISC_DATA_DIRECTORY=/external/dur`. UID `51773` ownership requirements are **unverified** in that repo's files and must be checked on Daytona.
2. **Expired passwords (`UnExpireUserPasswords` in `%SYS`):** **Unverified** in `sco-community-setup-example` and `sco-workbench` (neither repo documents it, though `sco-workbench/README.md` notes `401`/`403` errors mean checking `SCO_USER`/`SCO_PASSWORD` and namespace rights). Must be checked on Daytona during Gate 0.
3. **CSV header remapping & type coercion** (verified in `sco-workbench/backend/src/iris/sc-data-load-ops.ts` & `sc-data-mapping.ts`):
   - Primary key in `SC_Data` is `uid`, whereas shipped CSVs use `ID` or `id` — and `BOM.csv` uses `bomid`.
   - `BOM.csv` has spaced headers (`Parent Item Id`, `Unit of Measure`, `Is Alternate`) and `YES`/`NO` for `isAlternate` (`BIT` column requiring `1`/`0`).
   - `LOAD DATA` fails with `SQLCODE -400` on unmatched/unquoted headers, silently ignores `maxErrorCount`, and logs slow per-row diagnostics on duplicate `uid`s or orphan FKs (`SQLCODE -121`).
   - `CUBE` build lock: `%DeepSee.Utils.%BuildCube` holds a DeepSee lock until the Native SDK connection releases locks (`drainConnectionState()`).

---

## 6. Gate 0 Runbook (Daytona)

1. **Clone starter & start containers:**
   ```bash
   git clone https://github.com/isc-chlangle/sc-developer-contest-setup.git /tmp/sc-contest-setup
   cd /tmp/sc-contest-setup
   ./setup.sh
   ```
   *(If `./external` permission errors occur on `sco` container startup, check container logs and `chown` `./external` to the container's IRIS uid.)*
2. **Confirm SCO & Workbench are up:**
   - SCO Management Portal: `http://localhost:52773/csp/sys/%25CSP.Portal.Home.zen?$NAMESPACE=SC` (default user `superuser` / `SYS`).
   - SCO Workbench: `http://localhost:3000` (or `http://localhost:4300` if `--dev`).
   - If `401`/`403` occurs, check `superuser` password expiry in `%SYS` (`UnExpireUserPasswords`).
3. **Load CrunchCo dataset:**
   - Point Workbench `SAMPLE_DATA_DIR` (or copy `dataset/` into `sco-workbench/SampleData/CrunchCo`) and load via Workbench **Load sample data** page, OR run `LOAD DATA` in dependency order (inspecting `BOM.csv` header mapping first).
4. **Stop containers:**
   ```bash
   docker compose -f /tmp/sc-contest-setup/sco-ce-setup/docker-compose.yml down
   (cd /tmp/sc-contest-setup/sco-workbench && docker compose down)
   ```

---

## 7. Open Questions (To Verify in Gate 0)

1. Does `supplychainorchestrator-community:2026.1-1.7.3` require `chown 51773` on `./external` and `UnExpireUserPasswords("*")` in `%SYS` on Linux/Daytona?
2. Does `SC_Data.BOM` exist in namespace `SC` and what are its exact `INFORMATION_SCHEMA.COLUMNS` names for `bomid`, `Parent Item Id`, `Unit of Measure`, and `Is Alternate`?
3. Are `ProductInventory` rows in `SC_Data.ProductInventory` linked to `SC_Data.Product` (`PART*`) via `productId` or `itemId`?
4. What is the exact IRIS REST/CSP web application path or Atelier/Embedded Python setup for custom REST endpoints (Task 2 Next-Expiring Lot API) in `SC`?
5. What custom SCO class/table should store the Task 3 humidity readings, and which `analysisService` BPL (if any) is pre-installed in `SC`?
