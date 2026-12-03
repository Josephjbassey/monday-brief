"""Live SCO / IRIS loader for Sam's Monday Brief.

Queries the running SCO instance via Atelier SQL (`/api/atelier/v1/{ns}/action/query`),
SCO Issue API (`/api/{ns}/scdata/v1/issues`), and Task 2 Lot API (`/api/{ns}/holidayrush/v1/lot/{item}`).
"""

from __future__ import annotations

import base64
import json
import os
import urllib.request
from datetime import date, datetime
from typing import Optional

from brief import (
    DEFAULT_AS_OF,
    HumidityReading,
    InventoryLot,
    MondayBrief,
    ProductRevenue,
    SupplierPerformance,
    build_monday_brief,
)


class ScoClient:
    """Minimal HTTP Basic client for SCO REST & Atelier SQL endpoints."""

    def __init__(
        self,
        *,
        host: Optional[str] = None,
        port: Optional[int] = None,
        namespace: Optional[str] = None,
        user: Optional[str] = None,
        password: Optional[str] = None,
    ) -> None:
        self.host = host or os.environ.get("SCO_HOST", "localhost")
        self.port = int(port or os.environ.get("SCO_WEB_PORT", "52773"))
        self.namespace = namespace or os.environ.get("SCO_NAMESPACE", "SC")
        u = user or os.environ.get("SCO_USER", "SuperUser")
        p = password or os.environ.get("SCO_PASSWORD", "")
        token = base64.b64encode(f"{u}:{p}".encode("utf-8")).decode("ascii")
        self.base = f"http://{self.host}:{self.port}"
        self.headers = {"Authorization": f"Basic {token}", "Content-Type": "application/json"}

    def query(self, sql: str, parameters: Optional[list[object]] = None) -> list[dict[str, object]]:
        url = f"{self.base}/api/atelier/v1/{self.namespace}/action/query"
        body = json.dumps({"query": sql, "parameters": parameters or []}).encode("utf-8")
        req = urllib.request.Request(url, data=body, headers=self.headers, method="POST")
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return data.get("result", {}).get("content", [])

    def get_json(self, path: str) -> object:
        req = urllib.request.Request(f"{self.base}{path}", headers=self.headers, method="GET")
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))


def build_brief_from_sco(client: ScoClient, *, as_of: date = DEFAULT_AS_OF) -> MondayBrief:
    """Assemble Sam's Monday Brief from live SCO tables."""
    inv_rows = client.query(
        "SELECT uid, siteLocationId, productId, quantity, quantityUom, expirationDate "
        "FROM SC_Data.ProductInventory"
    )
    lots = [InventoryLot.from_record(r) for r in inv_rows]

    sup_rows = client.query(
        "SELECT s.uid AS supplierId, %EXACT(s.name) AS supplierName, "
        "COUNT(sh.ID) AS totalDeliveries, "
        "SUM(CASE WHEN sh.status = 'Delivered' AND sh.deliveredDateTime <= sh.committedTimeOfArrival THEN 1 ELSE 0 END) AS onTimeDeliveries "
        "FROM SC_Data.Supplier s "
        "LEFT JOIN SC_Data.SupplyShipment sh "
        "ON sh.supplierId = s.uid AND ("
        "sh.status = 'Delivered' OR "
        "(sh.status = 'Shipped' AND sh.committedTimeOfArrival IS NOT NULL "
        "AND SUBSTR(CAST(sh.committedTimeOfArrival AS VARCHAR(32)), 1, 10) < ?)) "
        "GROUP BY s.uid, %EXACT(s.name)",
        [as_of.isoformat()],
    )
    suppliers = [
        SupplierPerformance(
            supplier_id=str(r["supplierId"]),
            supplier_name=str(r["supplierName"]),
            total_deliveries=int(r["totalDeliveries"] or 0),
            on_time_deliveries=int(r["onTimeDeliveries"] or 0),
        )
        for r in sup_rows
    ]

    hum_rows = client.query(
        "SELECT uid, locationId, zoneId, zoneName, readingTimestamp, relativeHumidityPct, thresholdPct "
        "FROM SC_HolidayRush.HumidityReading"
    )
    readings = [
        HumidityReading(
            reading_id=str(r["uid"]),
            location_id=str(r["locationId"]),
            zone_id=str(r["zoneId"]),
            zone_name=str(r["zoneName"]),
            timestamp=datetime.fromisoformat(str(r["readingTimestamp"]).replace(" ", "T")),
            relative_humidity_pct=float(r["relativeHumidityPct"]),
            threshold_pct=float(r["thresholdPct"]),
        )
        for r in hum_rows
    ]

    late_rows = client.query(
        "SELECT COUNT(*) AS cnt FROM SC_Data.SalesOrder "
        "WHERE orderStatus IN ('Open', 'PartialShip') AND committedDeliveryDate IS NOT NULL "
        "AND SUBSTR(CAST(committedDeliveryDate AS VARCHAR(32)), 1, 10) < ?",
        [as_of.isoformat()],
    )
    late_count = int(late_rows[0]["cnt"]) if late_rows else 0

    rev_rows = client.query(
        "SELECT l.productId AS productId, COALESCE(%EXACT(p.name), l.productId) AS productName, "
        "SUM(l.value) AS revenue, MAX(l.valueCurrency) AS currency "
        "FROM SC_Data.SalesOrderLine l "
        "LEFT JOIN SC_Data.Product p ON p.uid = l.productId "
        "GROUP BY l.productId, %EXACT(p.name)"
    )
    revenues = [
        ProductRevenue(
            product_id=str(r["productId"]),
            product_name=str(r["productName"]),
            revenue=float(r["revenue"] or 0.0),
            currency=str(r["currency"] or "USD"),
        )
        for r in rev_rows
    ]

    return build_monday_brief(
        lots=lots,
        suppliers=suppliers,
        humidity_readings=readings,
        late_sales_orders_count=late_count,
        product_revenues=revenues,
        as_of=as_of,
    )
