"""Refresh data/raw/download_manifest.json from the files actually present.

Metadata (source URL, role, licence) is declared here; sizes and hashes are
computed from disk so the manifest cannot drift from the files.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"

SPECS = {
    "dft_collisions_last_5_years.csv": {
        "url": "https://data.dft.gov.uk/road-accidents-safety-data/dft-road-casualty-statistics-collision-last-5-years.csv",
        "description": "DfT STATS19 collision-level data, last 5 years (2021-2025), 513,801 rows x 44 columns",
        "licence": "Open Government Licence v3.0",
        "role": "primary collisions",
    },
    "dft_data_guide_2025.xlsx": {
        "url": "https://assets.publishing.service.gov.uk/media/6ab2a71d997a4b2950cced58/dft-road-casualty-statistics-road-safety-open-dataset-data-guide-2025.xlsx",
        "description": "DfT road safety open data guide 2025 (code book for severity, surface, weather, LSOA, injury-based flag)",
        "licence": "Open Government Licence v3.0",
        "role": "code book",
    },
    "ons_lsoa_density_mid2024.xlsx": {
        "url": "https://www.ons.gov.uk/file?uri=/peoplepopulationandcommunity/populationandmigration/populationestimates/datasets/lowersuperoutputareapopulationdensity/mid2022revisednov2025tomid2024/sapelsoapopulationdensity20222024.xlsx",
        "description": "ONS LSOA 2021 population density, mid-2022 revised to mid-2024 (England and Wales), 35,672 LSOAs",
        "licence": "Open Government Licence v3.0",
        "role": "primary density",
    },
    "ons_lsoa11_lsoa21_best_fit.csv": {
        "url": "https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/LSOA11_LSOA21_LAD22_EW_LU_v2/FeatureServer/0",
        "description": "ONS best-fit lookup: LSOA 2011 to LSOA 2021 to LAD 2022, England and Wales (34,753 LSOA11 rows)",
        "licence": "Open Government Licence v3.0",
        "role": "geography harmonisation",
    },
    "ons_lsoa_density_mid2020_2011lsoa.xlsx": {
        "url": "https://www.ons.gov.uk/file?uri=/peoplepopulationandcommunity/populationandmigration/populationestimates/datasets/lowersuperoutputareapopulationdensity/mid2020sape23dt11/sape23dt11mid2020lsoapopulationdensity.xlsx",
        "description": "ONS LSOA 2011 population density, mid-2020 (England and Wales); used only to validate the 2011-to-2021 harmonisation",
        "licence": "Open Government Licence v3.0",
        "role": "validation only",
    },
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    manifest_path = RAW / "download_manifest.json"
    old = {}
    if manifest_path.exists():
        for rec in json.loads(manifest_path.read_text(encoding="utf-8")):
            old[rec["name"]] = rec

    records = []
    for path in sorted(RAW.iterdir()):
        if not path.is_file() or path.name == "download_manifest.json" or path.name in {".gitkeep"}:
            continue
        spec = SPECS.get(path.name)
        if spec is None:
            raise SystemExit(f"No metadata for raw file: {path.name}")
        rec = {
            "name": path.name,
            "role": spec["role"],
            "url": spec["url"],
            "description": spec["description"],
            "licence": spec["licence"],
            "path": str(path.relative_to(ROOT)).replace("\\", "/"),
            "bytes": path.stat().st_size,
            "sha256": sha256(path),
            "retrieved_utc": old.get(path.name, {}).get(
                "downloaded_utc",
                old.get(path.name, {}).get("retrieved_utc", datetime.now(timezone.utc).isoformat()),
            ),
        }
        records.append(rec)

    manifest_path.write_text(
        json.dumps(records, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    for rec in records:
        print(f"{rec['role']:24s} {rec['name']:40s} {rec['bytes']:>12,}  {rec['sha256'][:16]}")
    print(f"\nWrote {manifest_path}")


if __name__ == "__main__":
    main()
