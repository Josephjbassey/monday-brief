"""Unit tests for Task 2: Next-Expiring Lot FEFO selection."""

from __future__ import annotations

import csv
import importlib.util
import os
import sys
import unittest
from datetime import date
from pathlib import Path

OFFICIAL_PRODUCT_INVENTORY_CSV = (
    Path(os.environ["CRUNCHCO_PRODUCT_INVENTORY_CSV"])
    if os.environ.get("CRUNCHCO_PRODUCT_INVENTORY_CSV")
    else Path(__file__).resolve().parents[2] / "sc-developer-contest-setup" / "dataset" / "productInventory.csv"
)

FEFO_PATH = (
    Path(__file__).resolve().parents[1]
    / "src"
    / "tasks"
    / "02-next-expiring-lot"
    / "fefo.py"
)
SPEC = importlib.util.spec_from_file_location("fefo", FEFO_PATH)
assert SPEC is not None and SPEC.loader is not None
fefo = importlib.util.module_from_spec(SPEC)
sys.modules["fefo"] = fefo
SPEC.loader.exec_module(fefo)

InventoryLot = fefo.InventoryLot
select_next_expiring_lot = fefo.select_next_expiring_lot


class TestNextExpiringLot(unittest.TestCase):
    def test_picks_earliest_eligible_lot_skipping_expired_and_3_week_window(self) -> None:
        lots = [
            InventoryLot("lot-expired", "LOC-WARE-001", "PART001", 25, "Each", date(2026, 12, 10)),
            InventoryLot("lot-today", "LOC-WARE-001", "PART001", 25, "Each", date(2026, 12, 11)),
            InventoryLot("lot-within-3w", "LOC-WARE-001", "PART001", 25, "Each", date(2026, 12, 24)),
            InventoryLot("lot-exact-3w", "LOC-WARE-001", "PART001", 25, "Each", date(2027, 1, 1)),
            InventoryLot("lot-best", "LOC-WARE-001", "PART001", 10, "Each", date(2027, 1, 2)),
            InventoryLot("lot-later", "LOC-WARE-001", "PART001", 40, "Each", date(2027, 3, 15)),
        ]

        res = select_next_expiring_lot("PART001", lots)

        self.assertIsNotNone(res.selected_lot)
        self.assertEqual(res.selected_lot.lot_id, "lot-best")
        self.assertEqual(res.days_until_expiry, 22)
        self.assertEqual(res.skipped_expired_count, 2)
        self.assertEqual(res.skipped_expiring_soon_count, 2)
        self.assertEqual(res.skipped_zero_qty_count, 0)

    def test_skips_zero_quantity_lots(self) -> None:
        lots = [
            InventoryLot("lot-empty", "LOC-WARE-001", "PART002", 0, "Each", date(2027, 1, 5)),
            InventoryLot("lot-full", "LOC-WARE-001", "PART002", 15, "Each", date(2027, 2, 1)),
        ]

        res = select_next_expiring_lot("PART002", lots)

        self.assertIsNotNone(res.selected_lot)
        self.assertEqual(res.selected_lot.lot_id, "lot-full")
        self.assertEqual(res.skipped_zero_qty_count, 1)

    def test_returns_none_when_no_eligible_lots(self) -> None:
        lots = [
            InventoryLot("lot-exp", "LOC-WARE-001", "PART003", 5, "Each", date(2026, 11, 30)),
            InventoryLot("lot-soon", "LOC-WARE-001", "PART003", 5, "Each", date(2026, 12, 20)),
        ]

        res = select_next_expiring_lot("PART003", lots)

        self.assertIsNone(res.selected_lot)
        self.assertIsNone(res.days_until_expiry)
        self.assertEqual(res.skipped_expired_count, 1)
        self.assertEqual(res.skipped_expiring_soon_count, 1)
        payload = res.to_dict()
        self.assertFalse(payload["found"])
        self.assertIsNone(payload["lot"])

    def test_filters_by_location_and_parses_csv_record(self) -> None:
        lots = [
            InventoryLot.from_record(
                {
                    "id": "179458b8-4e8d-4c9a-9d5d-e45fe68c8012",
                    "LocationId": "LOC-WARE-002",
                    "ProductId": "PART001",
                    "Quantity": "10",
                    "UoM": "Each",
                    "ExpirationDate": "2027-01-10 14:42:00",
                }
            ),
            InventoryLot.from_record(
                {
                    "id": "fcfaf48c-bf46-4329-b07e-d81b3103e5c4",
                    "LocationId": "LOC-WARE-001",
                    "ProductId": "PART001",
                    "Quantity": "10",
                    "UoM": "Each",
                    "ExpirationDate": "2028-02-10 17:56:00",
                }
            ),
        ]

        res = select_next_expiring_lot("PART001", lots, location_id="LOC-WARE-001")

        self.assertIsNotNone(res.selected_lot)
        self.assertEqual(res.selected_lot.lot_id, "fcfaf48c-bf46-4329-b07e-d81b3103e5c4")
        self.assertEqual(res.selected_lot.location_id, "LOC-WARE-001")

    @unittest.skipUnless(
        OFFICIAL_PRODUCT_INVENTORY_CSV.is_file(),
        f"Official productInventory.csv not found at {OFFICIAL_PRODUCT_INVENTORY_CSV}",
    )
    def test_official_product_inventory_csv_counts_and_fefo_pick(self) -> None:
        with OFFICIAL_PRODUCT_INVENTORY_CSV.open("r", encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle))

        lots = [InventoryLot.from_record(row) for row in rows]
        as_of = date(2026, 12, 11)
        cutoff = date(2027, 1, 1)

        expired = [lot for lot in lots if lot.expiration_date <= as_of]
        within_3w = [lot for lot in lots if as_of < lot.expiration_date <= cutoff]
        on_jan_1 = [lot for lot in lots if lot.expiration_date == cutoff]
        after_cutoff = [lot for lot in lots if lot.expiration_date > cutoff]
        zero_or_less = [lot for lot in lots if lot.quantity <= 0]

        self.assertEqual(len(lots), 120)
        self.assertEqual(len(expired), 8)
        self.assertEqual(len(within_3w), 54)
        self.assertEqual(len(on_jan_1), 3)
        self.assertEqual(len(after_cutoff), 58)
        self.assertEqual(len(zero_or_less), 1)

        res = select_next_expiring_lot("PART001", lots)
        self.assertIsNotNone(res.selected_lot)
        self.assertGreater(res.selected_lot.expiration_date, cutoff)

        eligible_part001 = [
            lot
            for lot in lots
            if lot.product_id == "PART001" and lot.quantity > 0 and lot.expiration_date > cutoff
        ]
        earliest_exp = min(lot.expiration_date for lot in eligible_part001)
        self.assertEqual(res.selected_lot.expiration_date, earliest_exp)
        self.assertEqual(res.selected_lot.lot_id, earliest_lot_id := res.selected_lot.lot_id)
        print(f"\nChosen PART001 lot from official CSV: {res.selected_lot}")

    def test_parses_live_sc_data_product_inventory_columns(self) -> None:
        lot = InventoryLot.from_record(
            {
                "uid": "179458b8-4e8d-4c9a-9d5d-e45fe68c8012",
                "siteLocationId": "LOC-WARE-001",
                "productId": "PART001",
                "quantity": 10,
                "quantityUom": "Each",
                "expirationDate": "2028-01-14 14:42:00",
            }
        )
        self.assertEqual(lot.lot_id, "179458b8-4e8d-4c9a-9d5d-e45fe68c8012")
        self.assertEqual(lot.location_id, "LOC-WARE-001")
        self.assertEqual(lot.product_id, "PART001")
        self.assertEqual(lot.quantity, 10.0)
        self.assertEqual(lot.uom, "Each")
        self.assertEqual(lot.expiration_date, date(2028, 1, 14))

    def test_null_and_invalid_expiry_skipped_gracefully(self) -> None:
        lots = [
            InventoryLot.from_record({"uid": "null-exp", "productId": "P", "quantity": 5, "expirationDate": None}),
            InventoryLot.from_record({"uid": "bad-exp", "productId": "P", "quantity": 5, "expirationDate": "not-a-date"}),
            InventoryLot.from_record({"uid": "good", "productId": "P", "quantity": 5, "expirationDate": "2027-05-01"}),
        ]
        res = select_next_expiring_lot("P", lots)
        self.assertIsNotNone(res.selected_lot)
        self.assertEqual(res.selected_lot.lot_id, "good")
        self.assertEqual(res.skipped_no_expiry_count, 2)

    def test_horolog_and_mixed_timezones_supported(self) -> None:
        lots = [
            InventoryLot.from_record({"uid": "tz-aware", "productId": "P", "quantity": 5, "expirationDate": "2027-03-01T10:00:00Z"}),
            InventoryLot.from_record({"uid": "tz-naive", "productId": "P", "quantity": 5, "expirationDate": "2027-03-01 08:00:00"}),
            InventoryLot.from_record({"uid": "horolog", "productId": "P", "quantity": 5, "expirationDate": "68000,3600"}),
        ]
        res = select_next_expiring_lot("P", lots)
        self.assertIsNotNone(res.selected_lot)
        self.assertEqual(res.selected_lot.lot_id, "tz-naive")

    def test_null_quantity_treated_as_zero(self) -> None:
        lot = InventoryLot.from_record({"uid": "q-null", "productId": "P", "quantity": None, "expirationDate": "2027-05-01"})
        self.assertEqual(lot.quantity, 0.0)
        res = select_next_expiring_lot("P", [lot])
        self.assertIsNone(res.selected_lot)
        self.assertEqual(res.skipped_zero_qty_count, 1)

    def test_tie_breaks_by_datetime_then_lot_id(self) -> None:
        lots = [
            InventoryLot.from_record({"uid": "z", "productId": "P", "quantity": 5, "expirationDate": "2027-03-01 06:00:00"}),
            InventoryLot.from_record({"uid": "a", "productId": "P", "quantity": 5, "expirationDate": "2027-03-01 18:00:00"}),
        ]
        res = select_next_expiring_lot("P", lots)
        self.assertIsNotNone(res.selected_lot)
        self.assertEqual(res.selected_lot.lot_id, "z")


if __name__ == "__main__":
    unittest.main()
