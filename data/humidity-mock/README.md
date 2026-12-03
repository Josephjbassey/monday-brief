# humidity-mock

Recorded mock humidity-by-zone feed for Task 3 (Humidity Alerts).

> **Note:** This data **extends** the official CrunchCo `dataset/` (which has no humidity CSV) and does not replace it. It is recorded mock data (`source=recorded-mock-weather-sensor`), not live sensor data.

### Location & Zones Note
- Official `locations.csv` has only `LOC-WARE-001` (`CrunchCo Distribution Center`, Harrisburg, PA) and **no** warehouse sub-zones.
- `ZONE-COOKIES`, `ZONE-CANDY`, `ZONE-CHOC`, and `ZONE-DOCK` are invented mock zones for this recorded feed, not SCO locations.

### `humidity_readings.csv`
- `location_id`: `LOC-WARE-001`
- `zone_id` / `zone_name`: `ZONE-COOKIES`, `ZONE-CANDY`, `ZONE-CHOC`, `ZONE-DOCK`
- `timestamp`: Covers `2026-11-20` through `2026-12-11` ("today")
- `relative_humidity_pct` vs `threshold_pct`: Winter baseline (39–50% RH) rising during the Dec 9–11 storm to breach thresholds in `ZONE-DOCK` (71.2% > 60%), `ZONE-COOKIES` (67.5% > 60%), and `ZONE-CANDY` (61.3% > 55%).
- `source`: `recorded-mock-weather-sensor`
