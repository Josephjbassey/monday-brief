#!/usr/bin/env python3
"""Load all 17 official CrunchCo CSVs into SC_Data in the running SCO container.

Handles SC_Data schema mapping (uid, siteLocationId, quantityUom, BIT coercion)
and foreign-key dependency order.
"""

from __future__ import annotations

import csv
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

DEFAULT_DATASET_DIR = Path(
    os.environ.get(
        "CRUNCHCO_DATASET_DIR",
        "/mnt/Development/Linux/hackathon/sc-developer-contest-setup/dataset",
    )
)
SCO_CONTAINER = os.environ.get("SCO_CONTAINER", "sco-ce-setup-sco-1")
SCO_NAMESPACE = os.environ.get("SCO_NAMESPACE", "SC")

LOAD_ORDER = [
    ("locations.csv", "Location"),
    ("carriers.csv", "Carrier"),
    ("suppliers.csv", "Supplier"),
    ("customers.csv", "Customer"),
    ("products.csv", "Product"),
    ("BOM.csv", "BOM"),
    ("inventoryThresholds.csv", "InventoryThreshold"),
    ("demandPlan.csv", "DemandPlan"),
    ("productInventory.csv", "ProductInventory"),
    ("purchaseOrders.csv", "PurchaseOrder"),
    ("purchaseOrderLines.csv", "PurchaseOrderLine"),
    ("salesOrders.csv", "SalesOrder"),
    ("salesOrderLines.csv", "SalesOrderLine"),
    ("supplyShipments.csv", "SupplyShipment"),
    ("supplyShipmentLines.csv", "SupplyShipmentLine"),
    ("salesShipments.csv", "SalesShipment"),
    ("salesShipmentLines.csv", "SalesShipmentLine"),
]

ALIASES = {
    "id": "uid",
    "bomid": "uid",
    "locationid": "siteLocationId",
    "location": "locationId",
    "product": "productId",
    "placeddate": "orderPlacedDate",
    "shipto": "shipToLocationId",
    "valuecurrency": "orderCurrency",
    "requestshipdate": "requestedShipDate",
    "shipdate": "actualShipDate",
    "eta": "estimatedTimeOfArrival",
    "deliverydate": "deliveredDateTime",
    "requesteddeliverydate": "requestedTimeOfArrival",
    "committeddeliverydate": "committedTimeOfArrival",
    "originid": "originLocationId",
    "destinationid": "destinationLocationId",
    "primarylocation": "primaryLocationId",
    "state": "stateProvince",
    "zip": "postalCode",
    "brand": "productBrand",
    "category": "productCategory",
    "family": "productFamily",
    "upperthreshold": "quantityUpperThreshold",
    "lowerthreshold": "quantityLowerThreshold",
    "periodlength": "timeFrameDays",
    "currency": "valueCurrency",
}


def norm(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", text.lower())


def fetch_sc_data_columns(container: str, namespace: str) -> dict[str, dict[str, str]]:
    table_list = ",".join(f"'{t}'" for _, t in LOAD_ORDER)
    query = (
        f"SELECT TABLE_NAME, COLUMN_NAME, DATA_TYPE FROM INFORMATION_SCHEMA.COLUMNS "
        f"WHERE TABLE_SCHEMA='SC_Data' AND TABLE_NAME IN ({table_list}) "
        f"ORDER BY TABLE_NAME, ORDINAL_POSITION"
    )
    cos = f'do ##class(%SQL.Statement).%ExecDirect(,"{query}").%Display()\nh\n'
    proc = subprocess.run(
        ["docker", "exec", "-i", container, "iris", "session", "IRIS", "-U", namespace],
        input=cos,
        text=True,
        capture_output=True,
        check=True,
    )
    tables: dict[str, dict[str, str]] = {}
    for line in proc.stdout.splitlines():
        parts = line.split("\t")
        if len(parts) == 3 and parts[0].strip() != "TABLE_NAME":
            t, c, dt = parts[0].strip(), parts[1].strip(), parts[2].strip()
            tables.setdefault(t, {})[c] = dt
    return tables


def main() -> int:
    dataset_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_DATASET_DIR
    if not dataset_dir.is_dir():
        print(f"Dataset directory not found: {dataset_dir}", file=sys.stderr)
        return 1

    tables = fetch_sc_data_columns(SCO_CONTAINER, SCO_NAMESPACE)
    with tempfile.TemporaryDirectory() as tmp:
        staged_dir = Path(tmp) / "crunchco-staged"
        staged_dir.mkdir(parents=True, exist_ok=True)
        load_cmds: list[str] = []

        for fn, tbl in LOAD_ORDER:
            cols = tables[tbl]
            cols_norm = {norm(c): c for c in cols if c != "ID"}
            with (dataset_dir / fn).open("r", encoding="utf-8", newline="") as handle:
                reader = csv.reader(handle)
                headers = next(reader)
                rows = list(reader)

            mapped: list[tuple[int, str, str]] = []
            for idx, header in enumerate(headers):
                nh = norm(header)
                target = None
                if nh in cols_norm:
                    target = cols_norm[nh]
                elif nh == "uom":
                    target = "quantityUom" if "quantityUom" in cols else ("unitOfMeasure" if "unitOfMeasure" in cols else None)
                elif nh == "quantity":
                    target = "quantity" if "quantity" in cols else ("quantityShipped" if "quantityShipped" in cols else None)
                elif nh == "orderlinenumber":
                    target = "purchaseOrderLineNumber" if "purchaseOrderLineNumber" in cols else ("salesOrderLineNumber" if "salesOrderLineNumber" in cols else None)
                elif nh == "orderlineid":
                    target = "purchaseOrderLineId" if "purchaseOrderLineId" in cols else ("salesOrderLineId" if "salesOrderLineId" in cols else None)
                elif nh == "orderid":
                    target = "purchaseOrderId" if "purchaseOrderId" in cols else ("salesOrderId" if "salesOrderId" in cols else None)
                elif nh == "shipmentid":
                    target = "supplyShipmentId" if "supplyShipmentId" in cols else ("salesShipmentId" if "salesShipmentId" in cols else None)
                elif nh == "status" and "orderStatus" in cols:
                    target = "orderStatus"
                elif nh in ALIASES and ALIASES[nh] in cols:
                    target = ALIASES[nh]
                if target:
                    mapped.append((idx, target, cols[target]))

            with (staged_dir / f"{tbl}.csv").open("w", encoding="utf-8", newline="") as out:
                writer = csv.writer(out)
                writer.writerow([m[1] for m in mapped])
                for row in rows:
                    out_row = []
                    for idx, _, dt in mapped:
                        val = row[idx] if idx < len(row) else ""
                        if dt == "bit":
                            low = val.strip().lower()
                            val = "1" if low in ("1", "true", "yes", "y") else ("0" if low in ("0", "false", "no", "n") else val)
                        out_row.append(val)
                    writer.writerow(out_row)

            col_list = ",".join(m[1] for m in mapped)
            load_cmds.append(
                f'LOAD DATA FROM FILE \'/tmp/crunchco-staged/{tbl}.csv\' INTO SC_Data.{tbl} ({col_list}) USING {{"from":{{"file":{{"header":true}}}}}}'
            )

        subprocess.run(
            ["docker", "cp", str(staged_dir), f"{SCO_CONTAINER}:/tmp/crunchco-staged"],
            check=True,
        )
        cos = "\n".join(
            f'do ##class(%SQL.Statement).%ExecDirect(,"{cmd.replace(chr(34), chr(34)*2)}")'
            for cmd in load_cmds
        ) + "\nh\n"
        subprocess.run(
            ["docker", "exec", "-i", SCO_CONTAINER, "iris", "session", "IRIS", "-U", SCO_NAMESPACE],
            input=cos,
            text=True,
            check=True,
        )

    print(f"Loaded {len(LOAD_ORDER)} CrunchCo tables into {SCO_NAMESPACE}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
