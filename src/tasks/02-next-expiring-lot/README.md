# 02-next-expiring-lot

Task 2: Next-Expiring Lot FEFO API (`/api/SC/holidayrush/v1/lot/:productId?locationId=`).

- Pure Python FEFO logic: `fefo.py` (skips expired `<= 2026-12-11`, 3-week cutoff `<= 2027-01-01`, `quantity <= 0`, and missing/invalid expiry; supports ISO timestamps, mixed timezones, and `$H` strings).
- IRIS Embedded Python adapter: `iris_adapter.py`
- IRIS `%CSP.REST` dispatch class: [LotAPI.cls](../../cls/SC/HolidayRush/LotAPI.cls)
