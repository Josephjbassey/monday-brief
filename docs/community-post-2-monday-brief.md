# Sam's Monday Brief: Solving CrunchCo's Holiday Rush with SCO, Workbench & Embedded Python

For the **Holiday Rush Supply Chain** contest, judges ask one question: *"Would Sam use this on a Monday morning in December?"*

Instead of making Sam hunt across four separate screens, we built **[monday-brief](https://github.com/Josephjbassey/monday-brief)** on **InterSystems SCO (`2026.1-1.7.3`)**, **Embedded Python**, and **SCO Workbench**:

## 1. Task 1 — Supplier Performance KPI
Built `CrunchCoSupplyShipmentCube` (`1,777` facts) and `SupplierOnTimeDelivery` Business KPI (`83%` overall), immediately surfacing CrunchCo's two chronic late suppliers:
- `Prairie Crunch Snacks` (`SUP-0005`): `59.6%` on-time (`159/267`)
- `Golden Oven Bakery` (`SUP-0002`): `63.7%` on-time (`186/292`)

## 2. Task 2 — Next-Expiring Lot API (Embedded Python + `%CSP.REST`)
Exposed `/api/SC/holidayrush/v1/lot/:productId` ([SC.HolidayRush.LotAPI.cls](../src/tasks/02-next-expiring-lot/SC.HolidayRush.LotAPI.cls)) backed by pure-Python FEFO logic ([fefo.py](../src/tasks/02-next-expiring-lot/fefo.py)) querying `SC_Data.ProductInventory`.

It skips zero-quantity, expired (`<= 2026-12-11`), and 3-week cutoff (`<= 2027-01-01`) lots, returning the next good lot to pick (verified across all 16 `PART*` items).

## 3. Task 3 — Humidity Alerts & Issue Management
Extended the official dataset with a recorded warehouse-zone humidity feed ([humidity_readings.csv](../data/humidity-mock/humidity_readings.csv)) for `LOC-WARE-001`, ingested it into `SC.HolidayRush.HumidityReading`, built `CrunchCoHumidityCube` + `WarehouseHumidityAlert` KPI, and raised `3` open issues in `SC_Data.Issue` for the Dec 9–11 storm breaches:
- `ZONE-DOCK`: `71.2%` RH (threshold `60.0%`)
- `ZONE-COOKIES`: `67.5%` RH (threshold `60.0%`)
- `ZONE-CANDY`: `61.3%` RH (threshold `55.0%`)

## 4. Task 4 — Warehouse Dashboard & Monday Brief CLI
Assembled a 5-tile Workbench Dashboard (`% expiring inventory` = `52%`, `# late sales orders` = `89`, `total revenue by product`, Supplier OTD, and Humidity Alerts), exported the cubes, KPIs, and dashboard as code in `src/workbench-export/`, and added a **Monday Brief** CLI (`--live` against SCO and offline CSV mode with 100% JSON parity).

Repository: https://github.com/Josephjbassey/monday-brief
