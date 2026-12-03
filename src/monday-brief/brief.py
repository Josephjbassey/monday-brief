"""Monday Brief aggregator for Sam, warehouse manager at CrunchCo Distribution.

Combines supplier on-time performance, FEFO expiring-lot status, humidity alerts,
late sales orders, and product revenue into a prioritized Monday-morning brief.
No auto-reorder; strictly decision support.
"""

from __future__ import annotations

import csv
import importlib.util
import sys
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path
from typing import Iterable, Optional

_FEFO_PATH = Path(__file__).resolve().parents[1] / "tasks" / "02-next-expiring-lot" / "fefo.py"
_SPEC = importlib.util.spec_from_file_location("fefo", _FEFO_PATH)
assert _SPEC is not None and _SPEC.loader is not None
_fefo = importlib.util.module_from_spec(_SPEC)
sys.modules.setdefault("fefo", _fefo)
_SPEC.loader.exec_module(_fefo)

DEFAULT_AS_OF = _fefo.DEFAULT_AS_OF
InventoryLot = _fefo.InventoryLot
select_next_expiring_lot = _fefo.select_next_expiring_lot


@dataclass(frozen=True)
class SupplierPerformance:
    supplier_id: str
    supplier_name: str
    total_deliveries: int
    on_time_deliveries: int

    @property
    def late_deliveries(self) -> int:
        return max(0, self.total_deliveries - self.on_time_deliveries)

    @property
    def on_time_pct(self) -> float:
        if self.total_deliveries <= 0:
            return 100.0
        return round((self.on_time_deliveries / self.total_deliveries) * 100.0, 1)


@dataclass(frozen=True)
class HumidityReading:
    reading_id: str
    location_id: str
    zone_id: str
    zone_name: str
    timestamp: datetime
    relative_humidity_pct: float
    threshold_pct: float

    @property
    def is_breach(self) -> bool:
        return self.relative_humidity_pct > self.threshold_pct


@dataclass(frozen=True)
class ProductRevenue:
    product_id: str
    product_name: str
    revenue: float
    currency: str = "USD"


@dataclass(frozen=True)
class ActionItem:
    severity: str  # "critical" | "warning" | "info"
    category: str
    summary: str


@dataclass(frozen=True)
class MondayBrief:
    as_of: date
    late_sales_orders_count: int
    expiring_inventory_pct: float
    total_lots: int
    expired_lots: int
    expiring_within_3w_lots: int
    supplier_performance: tuple[SupplierPerformance, ...]
    active_humidity_alerts: tuple[HumidityReading, ...]
    top_revenue_products: tuple[ProductRevenue, ...]
    action_items: tuple[ActionItem, ...]

    def to_dict(self) -> dict[str, object]:
        return {
            "asOf": self.as_of.isoformat(),
            "kpis": {
                "lateSalesOrdersCount": self.late_sales_orders_count,
                "expiringInventoryPct": self.expiring_inventory_pct,
                "totalLots": self.total_lots,
                "expiredLots": self.expired_lots,
                "expiringWithin3WeeksLots": self.expiring_within_3w_lots,
            },
            "supplierPerformance": [
                {
                    "supplierId": s.supplier_id,
                    "supplierName": s.supplier_name,
                    "totalDeliveries": s.total_deliveries,
                    "onTimeDeliveries": s.on_time_deliveries,
                    "lateDeliveries": s.late_deliveries,
                    "onTimePct": s.on_time_pct,
                }
                for s in self.supplier_performance
            ],
            "activeHumidityAlerts": [
                {
                    "readingId": h.reading_id,
                    "locationId": h.location_id,
                    "zoneId": h.zone_id,
                    "zoneName": h.zone_name,
                    "timestamp": h.timestamp.isoformat(),
                    "relativeHumidityPct": h.relative_humidity_pct,
                    "thresholdPct": h.threshold_pct,
                }
                for h in self.active_humidity_alerts
            ],
            "topRevenueProducts": [
                {
                    "productId": p.product_id,
                    "productName": p.product_name,
                    "revenue": round(p.revenue, 2),
                    "currency": p.currency,
                }
                for p in self.top_revenue_products
            ],
            "actionItems": [
                {"severity": a.severity, "category": a.category, "summary": a.summary}
                for a in self.action_items
            ],
        }

    def render_markdown(self) -> str:
        lines = [
            f"# CrunchCo Monday Brief (as of {self.as_of.isoformat()})",
            "",
            "## Priority Actions",
        ]
        if not self.action_items:
            lines.append("- All clear — no threshold breaches.")
        else:
            for item in self.action_items:
                lines.append(f"- **[{item.severity.upper()}] {item.category}:** {item.summary}")

        lines.extend(
            [
                "",
                "## Warehouse Snapshot",
                f"- **Expiring / Expired Inventory:** {self.expiring_inventory_pct}% "
                f"({self.expired_lots} expired, {self.expiring_within_3w_lots} within 3 weeks, of {self.total_lots} lots)",
                f"- **Late Sales Orders:** {self.late_sales_orders_count}",
                f"- **Active Humidity Alerts:** {len(self.active_humidity_alerts)}",
            ]
        )
        return "\n".join(lines)


def load_humidity_csv(csv_path: Path) -> list[HumidityReading]:
    """Load recorded humidity readings from CSV."""
    readings: list[HumidityReading] = []
    with csv_path.open("r", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            readings.append(
                HumidityReading(
                    reading_id=row["reading_id"].strip(),
                    location_id=row["location_id"].strip(),
                    zone_id=row["zone_id"].strip(),
                    zone_name=row["zone_name"].strip(),
                    timestamp=datetime.fromisoformat(row["timestamp"].strip()),
                    relative_humidity_pct=float(row["relative_humidity_pct"]),
                    threshold_pct=float(row["threshold_pct"]),
                )
            )
    return readings


def latest_humidity_alerts(readings: Iterable[HumidityReading]) -> list[HumidityReading]:
    """Return the latest reading per (location_id, zone_id) that breaches its threshold."""
    latest_by_zone: dict[tuple[str, str], HumidityReading] = {}
    for r in readings:
        key = (r.location_id, r.zone_id)
        prev = latest_by_zone.get(key)
        if prev is None or r.timestamp > prev.timestamp:
            latest_by_zone[key] = r
    breaches = [r for r in latest_by_zone.values() if r.is_breach]
    breaches.sort(key=lambda r: (r.relative_humidity_pct - r.threshold_pct), reverse=True)
    return breaches


def build_monday_brief(
    *,
    lots: Iterable[InventoryLot],
    suppliers: Iterable[SupplierPerformance],
    humidity_readings: Iterable[HumidityReading],
    late_sales_orders_count: int,
    product_revenues: Iterable[ProductRevenue],
    as_of: date = DEFAULT_AS_OF,
    supplier_warning_pct: float = 85.0,
) -> MondayBrief:
    """Assemble Sam's Monday Brief from normalized warehouse inputs."""
    lot_list = list(lots)
    total_lots = len(lot_list)
    expired = 0
    expiring_3w = 0
    # Use select_next_expiring_lot per distinct product to count expired/soon consistently.
    by_product: dict[str, list[InventoryLot]] = {}
    for lot in lot_list:
        by_product.setdefault(lot.product_id, []).append(lot)

    for prod_id, prod_lots in by_product.items():
        res = select_next_expiring_lot(prod_id, prod_lots, as_of=as_of)
        expired += res.skipped_expired_count
        expiring_3w += res.skipped_expiring_soon_count

    expiring_pct = round(((expired + expiring_3w) / total_lots) * 100.0, 1) if total_lots else 0.0

    sup_sorted = sorted(suppliers, key=lambda s: (s.on_time_pct, s.supplier_id))
    alerts = latest_humidity_alerts(humidity_readings)
    top_rev = sorted(product_revenues, key=lambda p: p.revenue, reverse=True)

    actions: list[ActionItem] = []
    for alert in alerts:
        actions.append(
            ActionItem(
                severity="critical",
                category="Humidity",
                summary=f"{alert.zone_name} ({alert.zone_id}) at {alert.relative_humidity_pct:.1f}% RH "
                f"(threshold {alert.threshold_pct:.1f}%).",
            )
        )
    if expired > 0 or expiring_3w > 0:
        actions.append(
            ActionItem(
                severity="warning",
                category="Expiring Stock",
                summary=f"{expired} expired lots to quarantine and {expiring_3w} lots expiring within 3 weeks.",
            )
        )
    for sup in sup_sorted:
        if sup.total_deliveries > 0 and sup.on_time_pct < supplier_warning_pct:
            actions.append(
                ActionItem(
                    severity="warning",
                    category="Supplier",
                    summary=f"{sup.supplier_name} ({sup.supplier_id}) at {sup.on_time_pct:.1f}% on-time "
                    f"({sup.late_deliveries} late of {sup.total_deliveries}).",
                )
            )
    if late_sales_orders_count > 0:
        actions.append(
            ActionItem(
                severity="warning",
                category="Sales Orders",
                summary=f"{late_sales_orders_count} late sales orders need dispatch follow-up.",
            )
        )

    return MondayBrief(
        as_of=as_of,
        late_sales_orders_count=late_sales_orders_count,
        expiring_inventory_pct=expiring_pct,
        total_lots=total_lots,
        expired_lots=expired,
        expiring_within_3w_lots=expiring_3w,
        supplier_performance=tuple(sup_sorted),
        active_humidity_alerts=tuple(alerts),
        top_revenue_products=tuple(top_rev),
        action_items=tuple(actions),
    )
