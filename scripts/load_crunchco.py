#!/usr/bin/env python3
"""Load the official CrunchCo dataset into SC_Data using SCO Workbench's official loader.

Copies the dataset folder into the running SCO Workbench container under
`/app/SampleData/CrunchCo` and invokes `POST /api/sample-data/load`.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

DEFAULT_DATASET_DIR = (
    Path(os.environ["CRUNCHCO_DATASET_DIR"])
    if os.environ.get("CRUNCHCO_DATASET_DIR")
    else Path(__file__).resolve().parents[2] / "sc-developer-contest-setup" / "dataset"
)
WORKBENCH_URL = os.environ.get("WORKBENCH_URL", "http://localhost:3000").rstrip("/")


def detect_workbench_container() -> str:
    if os.environ.get("WORKBENCH_CONTAINER"):
        return os.environ["WORKBENCH_CONTAINER"]
    out = subprocess.check_output(
        ["docker", "ps", "--filter", "publish=3000", "--format", "{{.Names}}"],
        text=True,
    ).strip()
    if out:
        return out.splitlines()[0]
    raise RuntimeError("No running SCO Workbench container found on port 3000. Set WORKBENCH_CONTAINER.")


def detect_workbench_token(container: str) -> str:
    if os.environ.get("WORKBENCH_API_TOKEN"):
        return os.environ["WORKBENCH_API_TOKEN"]
    logs = subprocess.check_output(["docker", "logs", container], stderr=subprocess.STDOUT, text=True)
    matches = re.findall(r"ephemeral API token for this run:\s*(\S+)", logs)
    if matches:
        return matches[-1]
    raise RuntimeError("Could not find Workbench API token. Set WORKBENCH_API_TOKEN.")


def main() -> int:
    dataset_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_DATASET_DIR
    if not dataset_dir.is_dir():
        print(f"Dataset directory not found: {dataset_dir}", file=sys.stderr)
        return 1

    container = detect_workbench_container()
    token = detect_workbench_token(container)

    subprocess.run(["docker", "exec", container, "mkdir", "-p", "/app/SampleData/CrunchCo"], check=True)
    for csv_file in sorted(dataset_dir.glob("*.csv")):
        subprocess.run(
            ["docker", "cp", str(csv_file), f"{container}:/app/SampleData/CrunchCo/{csv_file.name}"],
            check=True,
        )

    req = urllib.request.Request(
        f"{WORKBENCH_URL}/api/sample-data/load",
        data=json.dumps({"folder": "CrunchCo"}).encode("utf-8"),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=600) as resp:
        result = json.loads(resp.read().decode("utf-8"))
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
