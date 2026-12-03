"""Embedded Python IRIS SQL adapter for Task 2 (Next-Expiring Lot API).

This module is safe to import outside IRIS for unit testing; `iris` is only
imported when `fetch_lots_from_iris` is called inside an IRIS Python runtime.

Verified against live `SC_Data.ProductInventory` in namespace `SC`:
`uid, siteLocationId, productId, quantity, quantityUom, expirationDate`.
"""

from __future__ import annotations

from typing import Optional

from .fefo import DEFAULT_AS_OF, DEFAULT_MIN_SHELF_LIFE_DAYS, InventoryLot, select_next_expiring_lot


def fetch_lots_from_iris(product_id: str, location_id: Optional[str] = None) -> list[InventoryLot]:
    """Query SC_Data.ProductInventory via IRIS Embedded Python (`iris.sql.exec`)."""
    import iris  # type: ignore[import-not-found]

    if location_id:
        sql = (
            "SELECT uid, siteLocationId, productId, quantity, quantityUom, expirationDate "
            "FROM SC_Data.ProductInventory "
            "WHERE productId = ? AND siteLocationId = ?"
        )
        rs = iris.sql.exec(sql, product_id, location_id)
    else:
        sql = (
            "SELECT uid, siteLocationId, productId, quantity, quantityUom, expirationDate "
            "FROM SC_Data.ProductInventory "
            "WHERE productId = ?"
        )
        rs = iris.sql.exec(sql, product_id)

    lots: list[InventoryLot] = []
    for row in rs:
        lots.append(
            InventoryLot.from_record(
                {
                    "uid": row[0],
                    "siteLocationId": row[1],
                    "productId": row[2],
                    "quantity": row[3],
                    "quantityUom": row[4],
                    "expirationDate": row[5],
                }
            )
        )
    return lots


def get_next_expiring_lot_payload(
    product_id: str,
    *,
    location_id: Optional[str] = None,
) -> dict[str, object]:
    """Entry point for an IRIS REST / Embedded Python handler."""
    lots = fetch_lots_from_iris(product_id, location_id=location_id)
    result = select_next_expiring_lot(
        product_id,
        lots,
        as_of=DEFAULT_AS_OF,
        min_shelf_life_days=DEFAULT_MIN_SHELF_LIFE_DAYS,
        location_id=location_id,
    )
    return result.to_dict()
