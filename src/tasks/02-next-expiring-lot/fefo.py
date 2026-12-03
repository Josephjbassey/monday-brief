"""FEFO (First-Expired, First-Out) next-expiring lot selection for CrunchCo.

Designed to run both in standard Python (for unit testing) and inside
InterSystems IRIS Embedded Python (for Task 2: Next-Expiring Lot API).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timedelta
from typing import Iterable, Optional

DEFAULT_AS_OF = date(2026, 12, 11)
DEFAULT_MIN_SHELF_LIFE_DAYS = 21  # 3 weeks


@dataclass(frozen=True)
class InventoryLot:
    """Single inventory lot row matching SC_Data.ProductInventory fields."""

    lot_id: str
    location_id: str
    product_id: str
    quantity: float
    uom: str
    expiration_date: date

    @classmethod
    def from_record(cls, record: dict[str, object]) -> InventoryLot:
        """Build an InventoryLot from a CSV dict or SQL row mapping."""
        lot_id = str(record.get("uid") or record.get("id") or record.get("ID") or "").strip()
        location_id = str(
            record.get("siteLocationId")
            or record.get("locationId")
            or record.get("LocationId")
            or ""
        ).strip()
        product_id = str(record.get("productId") or record.get("ProductId") or "").strip()
        uom = str(
            record.get("quantityUom") or record.get("uom") or record.get("UoM") or "Each"
        ).strip()
        raw_qty = record.get("quantity") if "quantity" in record else record.get("Quantity", 0)
        quantity = float(raw_qty or 0)
        raw_exp = record.get("expirationDate") or record.get("ExpirationDate") or ""
        expiration_date = parse_expiration_date(str(raw_exp))
        return cls(
            lot_id=lot_id,
            location_id=location_id,
            product_id=product_id,
            quantity=quantity,
            uom=uom,
            expiration_date=expiration_date,
        )


@dataclass(frozen=True)
class LotSelectionResult:
    """Result of selecting the next-expiring eligible lot for an item."""

    product_id: str
    as_of: date
    cutoff_date: date
    selected_lot: Optional[InventoryLot]
    days_until_expiry: Optional[int]
    skipped_expired_count: int
    skipped_expiring_soon_count: int
    skipped_zero_qty_count: int
    message: str

    def to_dict(self) -> dict[str, object]:
        """Serialize to a JSON-friendly dict for IRIS REST responses."""
        lot_payload = None
        if self.selected_lot is not None:
            lot_payload = {
                "lotId": self.selected_lot.lot_id,
                "locationId": self.selected_lot.location_id,
                "productId": self.selected_lot.product_id,
                "quantity": self.selected_lot.quantity,
                "uom": self.selected_lot.uom,
                "expirationDate": self.selected_lot.expiration_date.isoformat(),
                "daysUntilExpiry": self.days_until_expiry,
            }
        return {
            "productId": self.product_id,
            "asOf": self.as_of.isoformat(),
            "cutoffDate": self.cutoff_date.isoformat(),
            "found": self.selected_lot is not None,
            "lot": lot_payload,
            "skipped": {
                "expired": self.skipped_expired_count,
                "expiringWithin3Weeks": self.skipped_expiring_soon_count,
                "zeroQuantity": self.skipped_zero_qty_count,
            },
            "message": self.message,
        }


def parse_expiration_date(value: str) -> date:
    """Parse ISO date or 'YYYY-MM-DD HH:MM:SS' timestamp into a date."""
    text = value.strip()
    if not text:
        raise ValueError("Expiration date cannot be empty.")
    try:
        return datetime.fromisoformat(text).date()
    except ValueError:
        return datetime.strptime(text[:10], "%Y-%m-%d").date()


def select_next_expiring_lot(
    product_id: str,
    lots: Iterable[InventoryLot],
    *,
    as_of: date = DEFAULT_AS_OF,
    min_shelf_life_days: int = DEFAULT_MIN_SHELF_LIFE_DAYS,
    location_id: Optional[str] = None,
) -> LotSelectionResult:
    """Return the in-stock lot that expires next after the 3-week safety window.

    Rules:
    - Filter to `product_id` (and `location_id` if provided).
    - Skip lots with `quantity <= 0`.
    - Skip already expired lots (`expiration_date <= as_of`).
    - Skip lots expiring within `min_shelf_life_days` (`expiration_date <= as_of + 21 days`).
    - Among remaining eligible lots, pick the one with the earliest `expiration_date`
      (tie-broken by `lot_id`).
    """
    target_product = product_id.strip()
    target_location = location_id.strip() if location_id else None
    cutoff_date = as_of + timedelta(days=min_shelf_life_days)

    eligible: list[InventoryLot] = []
    skipped_expired = 0
    skipped_soon = 0
    skipped_zero_qty = 0

    for lot in lots:
        if lot.product_id != target_product:
            continue
        if target_location and lot.location_id != target_location:
            continue
        if lot.quantity <= 0:
            skipped_zero_qty += 1
            continue
        if lot.expiration_date <= as_of:
            skipped_expired += 1
            continue
        if lot.expiration_date <= cutoff_date:
            skipped_soon += 1
            continue
        eligible.append(lot)

    if not eligible:
        return LotSelectionResult(
            product_id=target_product,
            as_of=as_of,
            cutoff_date=cutoff_date,
            selected_lot=None,
            days_until_expiry=None,
            skipped_expired_count=skipped_expired,
            skipped_expiring_soon_count=skipped_soon,
            skipped_zero_qty_count=skipped_zero_qty,
            message=f"No eligible in-stock lot found for {target_product} expiring after {cutoff_date.isoformat()}.",
        )

    eligible.sort(key=lambda item: (item.expiration_date, item.lot_id))
    best = eligible[0]
    days_left = (best.expiration_date - as_of).days

    return LotSelectionResult(
        product_id=target_product,
        as_of=as_of,
        cutoff_date=cutoff_date,
        selected_lot=best,
        days_until_expiry=days_left,
        skipped_expired_count=skipped_expired,
        skipped_expiring_soon_count=skipped_soon,
        skipped_zero_qty_count=skipped_zero_qty,
        message=f"Selected lot {best.lot_id} expiring {best.expiration_date.isoformat()} ({days_left} days from {as_of.isoformat()}).",
    )
