# 02-next-expiring-lot

Task 2: Given an item (`product_id`), return the in-stock lot that expires next (FEFO), skipping expired lots (`<= 2026-12-11`) and lots expiring within 3 weeks (`<= 2027-01-01`).

### Files
- `fefo.py` — pure Python FEFO selection logic (`InventoryLot`, `select_next_expiring_lot`).
- `iris_adapter.py` — Embedded Python `iris.sql.exec` adapter for `SC_Data.ProductInventory` (to be wired to an IRIS REST dispatch class after Gate 0).
