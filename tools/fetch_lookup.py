"""Download the ONS LSOA 2011 -> LSOA 2021 -> LAD 2022 best-fit lookup.

The ONS Open Geography Portal exposes this as an ArcGIS FeatureServer table.
The table has 34,753 rows and a 1,000-row page limit, so the script paginates.

Run from the project root:
    python tools/fetch_lookup.py
"""
from __future__ import annotations

import csv
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "raw" / "ons_lsoa11_lsoa21_best_fit.csv"

BASE = (
    "https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/"
    "LSOA11_LSOA21_LAD22_EW_LU_v2/FeatureServer/0/query"
)
FIELDS = "LSOA11CD,LSOA11NM,LSOA21CD,LSOA21NM,LAD22CD,LAD22NM"
PAGE = 1000


def main() -> None:
    rows: list[dict] = []
    offset = 0
    while True:
        response = requests.get(
            BASE,
            params={
                "where": "1=1",
                "outFields": FIELDS,
                "returnGeometry": "false",
                "f": "json",
                "resultOffset": offset,
                "resultRecordCount": PAGE,
                "orderByFields": "LSOA11CD",
            },
            timeout=90,
        )
        response.raise_for_status()
        payload = response.json()
        features = payload.get("features", [])
        for feature in features:
            rows.append(feature["attributes"])
        print(f"offset {offset:>6,}: {len(features):>4,} rows (total {len(rows):,})")
        if len(features) < PAGE:
            break
        offset += PAGE
        time.sleep(0.2)

    if not rows:
        raise RuntimeError("No rows returned; check the FeatureServer URL.")
    if len(rows) != 34753:
        print(f"WARNING: expected 34,753 rows, got {len(rows):,}")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    part = OUT.with_suffix(".csv.part")
    with part.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS.split(","))
        writer.writeheader()
        writer.writerows(rows)
    part.replace(OUT)
    print(f"Wrote {OUT} ({OUT.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
