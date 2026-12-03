# monday-brief

Sam's Monday-morning decision brief layer.

### Files
- `brief.py` — aggregates supplier on-time performance, FEFO expiring-lot risk, active humidity alerts, late sales orders, and top revenue products into a prioritized `MondayBrief` (JSON + Markdown). No auto-reorder.
- `csv_loader.py` — loads the official CrunchCo CSV snapshot + `data/humidity-mock/humidity_readings.csv` for offline ground-truth verification prior to live SCO wiring.
- `cli.py` — CLI runner (`python3 src/monday-brief/cli.py [--json] [--item PART001]`).
