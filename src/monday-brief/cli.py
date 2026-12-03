#!/usr/bin/env python3
"""CLI runner for Sam's Monday Brief over the CrunchCo CSV snapshot."""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

_THIS_DIR = Path(__file__).resolve().parent
_FEFO_DIR = _THIS_DIR.parent / "tasks" / "02-next-expiring-lot"
for _p in (str(_THIS_DIR), str(_FEFO_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from csv_loader import build_brief_from_csv, load_inventory_lots  # noqa: E402
from fefo import select_next_expiring_lot  # noqa: E402
from sco_loader import ScoClient, build_brief_from_sco  # noqa: E402


def _load_dotenv(env_path: Path) -> None:
    if not env_path.is_file():
        return
    for raw in env_path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, _, v = line.partition("=")
        k, v = k.strip(), v.strip().strip('"').strip("'")
        if k and v and k not in os.environ:
            os.environ[k] = v

DEFAULT_DATASET_DIR = (
    Path(os.environ["CRUNCHCO_DATASET_DIR"])
    if os.environ.get("CRUNCHCO_DATASET_DIR")
    else _THIS_DIR.parents[2] / "sc-developer-contest-setup" / "dataset"
)
DEFAULT_HUMIDITY_CSV = _THIS_DIR.parents[1] / "data" / "humidity-mock" / "humidity_readings.csv"


def main() -> int:
    _load_dotenv(_THIS_DIR.parents[1] / ".env")
    parser = argparse.ArgumentParser(description="Render Sam's Monday Brief from CrunchCo CSVs.")
    parser.add_argument("--live", action="store_true", help="Query live SCO instance instead of local CSVs.")
    parser.add_argument("--dataset-dir", type=Path, default=DEFAULT_DATASET_DIR)
    parser.add_argument("--humidity-csv", type=Path, default=DEFAULT_HUMIDITY_CSV)
    parser.add_argument("--json", action="store_true", help="Output JSON instead of Markdown.")
    parser.add_argument("--item", type=str, default=None, help="Optional ProductId for FEFO next-lot lookup.")
    args = parser.parse_args()

    if args.live:
        client = ScoClient()
        brief = build_brief_from_sco(client)
        if args.json:
            payload: dict[str, object] = brief.to_dict()
            if args.item:
                payload["nextExpiringLot"] = client.get_json(f"/api/{client.namespace}/holidayrush/v1/lot/{args.item}")
            print(json.dumps(payload, indent=2))
            return 0
        print(brief.render_markdown())
        print("\n## Supplier On-Time Delivery")
        for s in brief.supplier_performance:
            print(f"- {s.supplier_name} (`{s.supplier_id}`): {s.on_time_pct:.1f}% ({s.on_time_deliveries}/{s.total_deliveries})")
        print("\n## Top 5 Revenue Products")
        for p in brief.top_revenue_products[:5]:
            print(f"- {p.product_name} (`{p.product_id}`): ${p.revenue:,.2f} {p.currency}")
        if args.item:
            lot_res = client.get_json(f"/api/{client.namespace}/holidayrush/v1/lot/{args.item}")
            print(f"\n## Next-Expiring Lot ({args.item})\n- {lot_res.get('message')}")  # type: ignore[union-attr]
        return 0

    if not args.dataset_dir.is_dir():
        print(f"Dataset directory not found: {args.dataset_dir}", file=sys.stderr)
        return 1
    if not args.humidity_csv.is_file():
        print(f"Humidity CSV not found: {args.humidity_csv}", file=sys.stderr)
        return 1

    brief = build_brief_from_csv(args.dataset_dir, args.humidity_csv)
    if args.json:
        payload: dict[str, object] = brief.to_dict()
        if args.item:
            lots = load_inventory_lots(args.dataset_dir)
            payload["nextExpiringLot"] = select_next_expiring_lot(args.item, lots).to_dict()
        print(json.dumps(payload, indent=2))
        return 0

    print(brief.render_markdown())
    print("\n## Supplier On-Time Delivery")
    for s in brief.supplier_performance:
        print(f"- {s.supplier_name} (`{s.supplier_id}`): {s.on_time_pct:.1f}% ({s.on_time_deliveries}/{s.total_deliveries})")
    print("\n## Top 5 Revenue Products")
    for p in brief.top_revenue_products[:5]:
        print(f"- {p.product_name} (`{p.product_id}`): ${p.revenue:,.2f} {p.currency}")
    if args.item:
        lots = load_inventory_lots(args.dataset_dir)
        pick = select_next_expiring_lot(args.item, lots)
        print(f"\n## Next-Expiring Lot ({args.item})\n- {pick.message}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
