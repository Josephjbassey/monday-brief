"""Unit tests for the Monday Brief aggregator."""

from __future__ import annotations

import importlib.util
import os
import sys
import unittest
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BRIEF_DIR = ROOT / "src" / "monday-brief"
if str(BRIEF_DIR) not in sys.path:
    sys.path.insert(0, str(BRIEF_DIR))

BRIEF_PATH = BRIEF_DIR / "brief.py"
SPEC = importlib.util.spec_from_file_location("monday_brief", BRIEF_PATH)
assert SPEC is not None and SPEC.loader is not None
mb = importlib.util.module_from_spec(SPEC)
sys.modules["monday_brief"] = mb
SPEC.loader.exec_module(mb)

import csv_loader  # noqa: E402

OFFICIAL_DATASET_DIR = (
    Path(os.environ["CRUNCHCO_DATASET_DIR"])
    if os.environ.get("CRUNCHCO_DATASET_DIR")
    else Path(__file__).resolve().parents[2] / "sc-developer-contest-setup" / "dataset"
)


class TestMondayBrief(unittest.TestCase):
    def test_builds_prioritized_brief_with_real_mock_humidity(self) -> None:
        humidity_csv = ROOT / "data" / "humidity-mock" / "humidity_readings.csv"
        readings = mb.load_humidity_csv(humidity_csv)

        lots = [
            mb.InventoryLot("lot-1", "LOC-WARE-001", "PART001", 10, "Each", date(2026, 12, 10)),  # expired
            mb.InventoryLot("lot-2", "LOC-WARE-001", "PART001", 10, "Each", date(2026, 12, 25)),  # within 3w
            mb.InventoryLot("lot-3", "LOC-WARE-001", "PART001", 10, "Each", date(2027, 2, 1)),    # ok
            mb.InventoryLot("lot-4", "LOC-WARE-001", "PART002", 20, "Each", date(2027, 3, 1)),    # ok
        ]
        suppliers = [
            mb.SupplierPerformance("SUP-0001", "North Pole Confections", total_deliveries=10, on_time_deliveries=9),
            mb.SupplierPerformance("SUP-0002", "Golden Oven Bakery", total_deliveries=10, on_time_deliveries=7),
        ]
        revenues = [
            mb.ProductRevenue("PROD001", "Classic Holiday Cookie Basket", 12500.0),
            mb.ProductRevenue("PROD003", "Chocolate Deluxe Basket", 18900.0),
        ]

        brief = mb.build_monday_brief(
            lots=lots,
            suppliers=suppliers,
            humidity_readings=readings,
            late_sales_orders_count=4,
            product_revenues=revenues,
        )

        self.assertEqual(brief.total_lots, 4)
        self.assertEqual(brief.expired_lots, 1)
        self.assertEqual(brief.expiring_within_3w_lots, 1)
        self.assertEqual(brief.expiring_inventory_pct, 50.0)
        self.assertEqual(brief.late_sales_orders_count, 4)
        # Latest readings on 2026-12-11: ZONE-DOCK (71.2>60), ZONE-COOKIES (67.5>60), ZONE-CANDY (61.3>55)
        self.assertEqual(len(brief.active_humidity_alerts), 3)
        self.assertEqual(brief.active_humidity_alerts[0].zone_id, "ZONE-DOCK")
        self.assertEqual(brief.top_revenue_products[0].product_id, "PROD003")

        md = brief.render_markdown()
        self.assertIn("CrunchCo Monday Brief (as of 2026-12-11)", md)
        self.assertIn("Golden Oven Bakery", md)
        self.assertIn("[CRITICAL] Humidity", md)

    def test_latest_humidity_alerts_ignores_resolved_older_breaches(self) -> None:
        readings = [
            mb.HumidityReading("H1", "LOC-WARE-001", "ZONE-A", "Zone A", datetime(2026, 12, 10, 8, 0), 70.0, 60.0),
            mb.HumidityReading("H2", "LOC-WARE-001", "ZONE-A", "Zone A", datetime(2026, 12, 11, 8, 0), 50.0, 60.0),
        ]
        self.assertEqual(mb.latest_humidity_alerts(readings), [])

    @unittest.skipUnless(
        OFFICIAL_DATASET_DIR.is_dir(),
        f"Official CrunchCo dataset not found at {OFFICIAL_DATASET_DIR}",
    )
    def test_builds_brief_from_official_crunchco_dataset(self) -> None:
        humidity_csv = ROOT / "data" / "humidity-mock" / "humidity_readings.csv"
        brief = csv_loader.build_brief_from_csv(OFFICIAL_DATASET_DIR, humidity_csv)

        self.assertEqual(brief.total_lots, 120)
        self.assertEqual(brief.expired_lots, 8)
        self.assertEqual(brief.expiring_within_3w_lots, 54)
        self.assertEqual(brief.late_sales_orders_count, 89)
        self.assertEqual(len(brief.active_humidity_alerts), 3)
        self.assertGreater(len(brief.supplier_performance), 0)
        self.assertGreater(len(brief.top_revenue_products), 0)


if __name__ == "__main__":
    unittest.main()
