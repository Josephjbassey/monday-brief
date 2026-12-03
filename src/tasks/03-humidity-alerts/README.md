# 03-humidity-alerts

Task 3: Humidity Alerts for CrunchCo's warehouse (`LOC-WARE-001`).

- Persistent SCO class + Embedded Python ingestors (`IngestFromUrl`, `IngestFromCsv`) + idempotent REST issue creator (`EvaluateIssues` via `POST /api/SC/scdata/v1/issues`): [HumidityReading.cls](../../cls/SC/HolidayRush/HumidityReading.cls)
- External mock weather HTTP feed (no API key required): `mock_weather_server.py` (serves [humidity_readings.csv](../../../data/humidity-mock/humidity_readings.csv) as JSON)
- Cube: [CrunchCoHumidityCube.cls](../../cls/SC/Workbench/Cube/CrunchCoHumidityCube.cls) (`LatestFlag` + `BreachFlag`)
- KPI (`WarehouseHumidityAlert`): [kpis.json](../../workbench-export/kpis.json) (`3` active zone breaches)
