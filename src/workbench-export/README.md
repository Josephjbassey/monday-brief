# workbench-export

Exported SCO & SCO Workbench artifacts as code:

- Cubes (`src/cls/SC/Workbench/Cube/`):
  - `CrunchCoSupplyShipmentCube.cls` — Task 1 supplier on-time delivery (`1,777` facts)
  - `CrunchCoProductInventoryCube.cls` — Task 4 expiring inventory (`120` facts)
  - `CrunchCoSalesOrderCube.cls` — Task 4 late `Open`/`PartialShip` sales orders (`3,620` facts)
  - `CrunchCoSalesOrderLineCube.cls` — Task 4 revenue by product (`7,161` facts)
  - `CrunchCoHumidityCube.cls` — Task 3 warehouse humidity (`19` facts)
- `kpis.json` — Exported Business KPIs (`SupplierOnTimeDelivery`, `ExpiringInventoryPct`, `LateSalesOrdersCount`, `WarehouseHumidityAlert`)
- `dashboard.json` — Exported Workbench Dashboard layout (`schemaVersion: 1`, 6 tiles including open issues table)
