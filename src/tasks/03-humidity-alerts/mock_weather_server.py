#!/usr/bin/env python3
"""Minimal external mock weather/humidity HTTP feed for Task 3 (no API key required)."""

from __future__ import annotations

import csv
import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

CSV_PATH = Path(
    os.environ.get(
        "HUMIDITY_CSV_PATH",
        Path(__file__).resolve().parents[3] / "data" / "humidity-mock" / "humidity_readings.csv",
    )
)


class HumidityHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:  # noqa: N802
        if self.path not in ("/", "/humidity", "/humidity.json"):
            self.send_response(404)
            self.end_headers()
            return
        with CSV_PATH.open("r", encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle))
        body = json.dumps({"location": "LOC-WARE-001", "readings": rows}).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args: object) -> None:
        return


def main() -> None:
    port = int(os.environ.get("HUMIDITY_FEED_PORT", "8765"))
    server = HTTPServer(("0.0.0.0", port), HumidityHandler)
    print(f"Serving humidity feed on http://0.0.0.0:{port}/humidity")
    server.serve_forever()


if __name__ == "__main__":
    main()
