"""Download the project's candidate datasets with integrity metadata.

Run from the project root:
    python tools/fetch_data.py

The script is intentionally explicit: each URL is a primary source, and each
download is written to a temporary .part file, hashed, then renamed.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"

DATASETS = {
    "dft_collisions_last_5_years.csv": {
        "url": "https://data.dft.gov.uk/road-accidents-safety-data/dft-road-casualty-statistics-collision-last-5-years.csv",
        "description": "DfT STATS19 collision-level data, last 5 years (2021-2025)",
        "min_bytes": 90_000_000,
        "licence": "Open Government Licence v3.0",
    },
    "dft_data_guide_2025.xlsx": {
        "url": "https://assets.publishing.service.gov.uk/media/6ab2a71d997a4b2950cced58/dft-road-casualty-statistics-road-safety-open-dataset-data-guide-2025.xlsx",
        "description": "DfT road safety open data guide 2025 (code book)",
        "min_bytes": 50_000,
        "licence": "Open Government Licence v3.0",
    },
    "ons_lsoa_density_mid2024.xlsx": {
        "url": "https://www.ons.gov.uk/file?uri=/peoplepopulationandcommunity/populationandmigration/populationestimates/datasets/lowersuperoutputareapopulationdensity/mid2022revisednov2025tomid2024/sapelsoapopulationdensity20222024.xlsx",
        "description": "ONS LSOA population density, mid-2022 revised to mid-2024 (England and Wales)",
        "min_bytes": 1_000_000,
        "licence": "Open Government Licence v3.0",
    },
    "ons_lsoa_density_mid2020_2011lsoa.xlsx": {
        "url": "https://www.ons.gov.uk/file?uri=/peoplepopulationandcommunity/populationandmigration/populationestimates/datasets/lowersuperoutputareapopulationdensity/mid2020sape23dt11/sape23dt11mid2020lsoapopulationdensity.xlsx",
        "description": "ONS LSOA 2011 population density, mid-2020; validation of the 2011-to-2021 harmonisation",
        "min_bytes": 1_000_000,
        "licence": "Open Government Licence v3.0",
    },
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def download(name: str, spec: dict, force: bool = False) -> dict:
    RAW.mkdir(parents=True, exist_ok=True)
    dest = RAW / name
    if dest.exists() and not force and dest.stat().st_size >= spec["min_bytes"]:
        print(f"[skip] {name} already exists ({dest.stat().st_size:,} bytes)")
        return {
            "name": name,
            "url": spec["url"],
            "description": spec["description"],
            "licence": spec["licence"],
            "path": str(dest.relative_to(ROOT)),
            "bytes": dest.stat().st_size,
            "sha256": sha256(dest),
            "status": "pre-existing",
            "downloaded_utc": None,
        }

    part = dest.with_suffix(dest.suffix + ".part")
    print(f"[get ] {name}")
    print(f"       {spec['url']}")
    started = time.time()
    with requests.get(spec["url"], stream=True, timeout=120) as r:
        r.raise_for_status()
        total = int(r.headers.get("Content-Length") or 0)
        written = 0
        with part.open("wb") as f:
            for chunk in r.iter_content(chunk_size=1024 * 1024):
                if not chunk:
                    continue
                f.write(chunk)
                written += len(chunk)
                if total and written % (10 * 1024 * 1024) < 1024 * 1024:
                    print(f"       {written / 1e6:.1f}/{total / 1e6:.1f} MB")
                elif not total and written % (10 * 1024 * 1024) < 1024 * 1024:
                    print(f"       {written / 1e6:.1f} MB")
    elapsed = time.time() - started
    if part.stat().st_size < spec["min_bytes"]:
        raise RuntimeError(
            f"{name}: downloaded {part.stat().st_size:,} bytes, below expected minimum "
            f"{spec['min_bytes']:,}; refusing to accept."
        )
    part.replace(dest)
    digest = sha256(dest)
    print(f"[ok  ] {name}: {dest.stat().st_size:,} bytes, sha256={digest[:16]}..., {elapsed:.1f}s")
    return {
        "name": name,
        "url": spec["url"],
        "description": spec["description"],
        "licence": spec["licence"],
        "path": str(dest.relative_to(ROOT)),
        "bytes": dest.stat().st_size,
        "sha256": digest,
        "status": "downloaded",
        "downloaded_utc": datetime.now(timezone.utc).isoformat(),
        "elapsed_seconds": round(elapsed, 2),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="re-download even if present")
    ap.add_argument("--only", nargs="*", help="subset of dataset names")
    args = ap.parse_args()

    names = args.only or list(DATASETS)
    records = []
    for name in names:
        if name not in DATASETS:
            sys.exit(f"Unknown dataset: {name}. Choose from: {', '.join(DATASETS)}")
        records.append(download(name, DATASETS[name], force=args.force))

    manifest = RAW / "download_manifest.json"
    existing = []
    if manifest.exists():
        try:
            existing = json.loads(manifest.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            existing = []
    by_name = {r["name"]: r for r in existing}
    for r in records:
        by_name[r["name"]] = r
    manifest.write_text(
        json.dumps(list(by_name.values()), indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"\nManifest: {manifest}")


if __name__ == "__main__":
    main()
