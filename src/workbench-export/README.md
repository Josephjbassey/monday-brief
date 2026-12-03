# workbench-export

Exported SCO & SCO Workbench artifacts as code:

- `cubes/SC.Workbench.Cube.CrunchCoSupplyShipmentCube.cls` — Task 1 supplier on-time delivery cube (`1777` facts)
- `cubes/SC.Workbench.Cube.CrunchCoProductInventoryCube.cls` — Task 4 expiring inventory cube (`120` facts)
- `cubes/SC.Workbench.Cube.CrunchCoSalesOrderCube.cls` — Task 4 late open sales orders cube (`3620` facts)
- `cubes/SC.Workbench.Cube.CrunchCoSalesOrderLineCube.cls` — Task 4 revenue by product cube (`7161` facts)
- `cubes/SC.Workbench.Cube.CrunchCoHumidityCube.cls` — Task 3 warehouse humidity cube (`19` facts)
- `kpis.json` — Exported Business KPIs (`SupplierOnTimeDelivery`, `ExpiringInventoryPct`, `LateSalesOrdersCount`, `WarehouseHumidityAlert`)
- `dashboard.json` — Exported Workbench Dashboard layout (`schemaVersion: 1`, 5 tiles)
