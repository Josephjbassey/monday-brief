"""Load CrunchCo official dataset CSVs + recorded humidity mock into MondayBrief.

Used for offline verification and ground-truth comparison against live SCO
Cubes, Business KPIs, and Issues after Gate 0.
"""

from __future__ import annotations

import csv
from datetime import date, datetime
from pathlib import Path
from typing import Optional

from brief import (
    DEFAULT_AS_OF,
    InventoryLot,
    MondayBrief,
    ProductRevenue,
    SupplierPerformance,
    build_monday_brief,
    load_humidity_csv,
)


def _parse_dt_date(raw: str) -> Optional[date]:
    text = raw.strip()
    if not text:
        return None
    try:
        return datetime.fromisoformat(text).date()
    except ValueError:
        return datetime.strptime(text[:10], "%Y-%m-%d").date()


def load_supplier_performance(dataset_dir: Path, *, as_of: date = DEFAULT_AS_OF) -> list[SupplierPerformance]:
    """Compute on-time performance by supplier (DeliveryDate <= CommittedDeliveryDate, plus overdue in-transit)."""
    names: dict[str, str] = {}
    with (dataset_dir / "suppliers.csv").open("r", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            names[row["ID"].strip()] = row["Name"].strip()

    totals: dict[str, int] = {sid: 0 for sid in names}
    on_time: dict[str, int] = {sid: 0 for sid in names}

    with (dataset_dir / "supplyShipments.csv").open("r", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            status = row["Status"].strip()
            sid = row["SupplierId"].strip()
            committed = _parse_dt_date(row.get("CommittedDeliveryDate", ""))
            if committed is None:
                continue
            if status == "Delivered":
                deliv = _parse_dt_date(row.get("DeliveryDate", ""))
                if deliv is None:
                    continue
                totals[sid] = totals.get(sid, 0) + 1
                if deliv <= committed:
                    on_time[sid] = on_time.get(sid, 0) + 1
            elif status == "Shipped" and committed < as_of:
                totals[sid] = totals.get(sid, 0) + 1

    return [
        SupplierPerformance(
            supplier_id=sid,
            supplier_name=names.get(sid, sid),
            total_deliveries=totals[sid],
            on_time_deliveries=on_time[sid],
        )
        for sid in sorted(totals)
    ]


def load_inventory_lots(dataset_dir: Path) -> list[InventoryLot]:
    """Load CrunchCo productInventory.csv into InventoryLot records."""
    with (dataset_dir / "productInventory.csv").open("r", encoding="utf-8", newline="") as handle:
        return [InventoryLot.from_record(row) for row in csv.DictReader(handle)]


def count_late_open_sales_orders(dataset_dir: Path, *, as_of: date = DEFAULT_AS_OF) -> int:
    """Count Open or PartialShip sales orders whose CommittedDeliveryDate is before `as_of`."""
    late = 0
    with (dataset_dir / "salesOrders.csv").open("r", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            if row["Status"].strip() not in ("Open", "PartialShip"):
                continue
            committed = _parse_dt_date(row.get("CommittedDeliveryDate", ""))
            if committed is not None and committed < as_of:
                late += 1
    return late


def load_product_revenues(dataset_dir: Path) -> list[ProductRevenue]:
    """Sum salesOrderLines Value by ProductId, joined with products.csv names."""
    prod_names: dict[str, str] = {}
    with (dataset_dir / "products.csv").open("r", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            prod_names[row["ID"].strip()] = row["Name"].strip()

    totals: dict[str, float] = {}
    currencies: dict[str, str] = {}
    with (dataset_dir / "salesOrderLines.csv").open("r", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            pid = row["ProductId"].strip()
            val = float(row.get("Value") or 0.0)
            totals[pid] = totals.get(pid, 0.0) + val
            currencies.setdefault(pid, (row.get("Currency") or "USD").strip())

    return [
        ProductRevenue(
            product_id=pid,
            product_name=prod_names.get(pid, pid),
            revenue=totals[pid],
            currency=currencies[pid],
        )
        for pid in totals
    ]


def build_brief_from_csv(
    dataset_dir: Path,
    humidity_csv: Path,
    *,
    as_of: date = DEFAULT_AS_OF,
) -> MondayBrief:
    """Build Sam's Monday Brief from CrunchCo CSVs and the recorded humidity feed."""
    return build_monday_brief(
        lots=load_inventory_lots(dataset_dir),
        suppliers=load_supplier_performance(dataset_dir, as_of=as_of),
        humidity_readings=load_humidity_csv(humidity_csv),
        late_sales_orders_count=count_late_open_sales_orders(dataset_dir, as_of=as_of),
        product_revenues=load_product_revenues(dataset_dir),
        as_of=as_of,
    )
