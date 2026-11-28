"""Final integrity check for the CISC7204 Team 05 data package.

Run from the project root:
    python tools/final_check.py

Exits non-zero if any invariant fails.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROC = ROOT / "data" / "processed"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    failures: list[str] = []
    checks: list[tuple[str, bool, str]] = []

    def check(name: str, ok: bool, detail: str) -> None:
        checks.append((name, ok, detail))
        if not ok:
            failures.append(name)

    df = pd.read_csv(
        PROC / "collisions_analysis.csv",
        dtype={"collision_index": str, "lsoa_original": str, "lsoa21": str, "surface": str, "density_q": str},
        low_memory=False,
    )
    density = pd.read_csv(PROC / "lsoa_density_2021.csv", dtype={"lsoa21": str})

    check("rows", len(df) == 513_801, f"{len(df):,}")
    check("unique collision ids", df["collision_index"].is_unique, f"{df['collision_index'].nunique():,}")
    check("years", sorted(df["collision_year"].unique().tolist()) == [2021, 2022, 2023, 2024, 2025], str(sorted(df["collision_year"].unique().tolist())))
    check("GB surface sample", int(df["analysis_surface"].sum()) == 503_553, f"{int(df['analysis_surface'].sum()):,}")
    check("density sample", int(df["analysis_density"].sum()) == 482_971, f"{int(df['analysis_density'].sum()):,}")
    check("E&W density rows", int(df["density_valid"].sum()) == 493_214, f"{int(df['density_valid'].sum()):,}")
    check("Scotland no density", int(((df["country"] == "S") & df["density_valid"]).sum()) == 0, "0")
    check("density rows", len(density) == 35_672, f"{len(density):,}")
    check("unique LSOA21", density["lsoa21"].is_unique, f"{density['lsoa21'].nunique():,}")
    check("quartile counts", density["density_q"].value_counts().nunique() == 1 and int(density["density_q"].value_counts().iloc[0]) == 8_918, str(density["density_q"].value_counts().to_dict()))
    check("no missing density", int(density["density"].isna().sum()) == 0, "0")

    manifest = json.loads((RAW / "download_manifest.json").read_text(encoding="utf-8"))
    for rec in manifest:
        path = ROOT / rec["path"]
        ok = path.exists() and path.stat().st_size == rec["bytes"] and sha256(path) == rec["sha256"]
        check(f"manifest:{rec['name']}", ok, f"{path.stat().st_size if path.exists() else 'MISSING'} bytes")

    required = [
        PROC / "collisions_analysis.csv",
        PROC / "lsoa_density_2021.csv",
        PROC / "validation_report.md",
        PROC / "data_quality_report.json",
        RAW / "download_manifest.json",
        ROOT / "data" / "DATA_DICTIONARY.md",
        ROOT / "notes" / "05_DATA_DECISION.md",
        ROOT / "output" / "CISC7204_Team05_DataPackage.zip",
        ROOT / "output" / "fig_preliminary_surface_by_density.png",
    ]
    for path in required:
        check(f"exists:{path.relative_to(ROOT)}", path.exists(), f"{path.stat().st_size if path.exists() else 'MISSING'} bytes")

    width = max(len(name) for name, _, _ in checks)
    for name, ok, detail in checks:
        print(f"{'PASS' if ok else 'FAIL'}  {name:<{width}}  {detail}")

    if failures:
        raise SystemExit(f"\n{len(failures)} check(s) failed: {failures}")
    print(f"\nAll {len(checks)} checks passed.")


if __name__ == "__main__":
    main()
