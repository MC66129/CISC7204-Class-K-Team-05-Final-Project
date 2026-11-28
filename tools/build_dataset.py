"""Build the harmonised analysis table for the CISC7204 Team 05 project.

Inputs (all in data/raw/):
  - dft_collisions_last_5_years.csv
  - ons_lsoa_density_mid2024.xlsx
  - ons_lsoa11_lsoa21_best_fit.csv

Outputs (data/processed/):
  - lsoa_density_2021.csv
  - collisions_analysis.csv
  - data_quality_report.json
  - analysis_flow.csv

Key decision: the DfT LSOA field changes vintage across the five years.
Empirically, 2021-2023 rows use LSOA 2011 codes, while 2024-2025 rows use
LSOA 2021 codes. The ONS best-fit lookup is used to map the 2011 codes to
2021 codes, so every England/Wales collision can be joined to one consistent
mid-2024 density table.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"
OUT.mkdir(parents=True, exist_ok=True)

COLLISIONS = RAW / "dft_collisions_last_5_years.csv"
DENSITY = RAW / "ons_lsoa_density_mid2024.xlsx"
LOOKUP = RAW / "ons_lsoa11_lsoa21_best_fit.csv"

YEARS = [2021, 2022, 2023, 2024, 2025]
SURFACE_MAP = {
    1: "dry",
    2: "wet_damp",
    3: "snow",
    4: "frost_ice",
    5: "flood",
    6: "other",
    7: "other",
    -1: "missing",
    9: "unknown",
}
WEATHER_MAP = {
    1: "fine_no_wind",
    2: "rain_no_wind",
    3: "snow_no_wind",
    4: "fine_high_wind",
    5: "rain_high_wind",
    6: "snow_high_wind",
    7: "fog_mist",
    8: "other",
    -1: "missing",
    9: "unknown",
}


def load_density() -> pd.DataFrame:
    df = pd.read_excel(
        DENSITY,
        sheet_name="Mid-2022 to mid-2024 LSOA",
        header=3,
        dtype={"LSOA 2021 Code": str, "LAD 2023 Code": str},
    )
    df = df[df["LSOA 2021 Code"].astype(str).str.match(r"^[EW]\d{8}$", na=False)].copy()
    df = df.rename(
        columns={
            "LAD 2023 Code": "lad_code",
            "LAD 2023 Name": "lad_name",
            "LSOA 2021 Code": "lsoa21",
            "LSOA 2021 Name": "lsoa21_name",
            "Area Sq Km": "area_sq_km",
            "Mid-2024: Population": "population_mid2024",
            "Mid-2024: People per Sq Km": "density",
        }
    )
    for c in ["area_sq_km", "population_mid2024", "density"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df = df[
        [
            "lsoa21",
            "lsoa21_name",
            "lad_code",
            "lad_name",
            "area_sq_km",
            "population_mid2024",
            "density",
        ]
    ].copy()
    assert df["lsoa21"].is_unique, "density table has duplicate LSOA21 codes"
    assert df["density"].notna().all(), "density table has missing density"
    # Area-level quartiles: equal number of LSOAs, not equal number of collisions.
    df["density_q"] = pd.qcut(
        df["density"], 4, labels=["Q1 lowest", "Q2", "Q3", "Q4 highest"]
    )
    return df


def load_lookup() -> pd.DataFrame:
    df = pd.read_csv(LOOKUP, dtype=str)
    df = df.rename(
        columns={
            "LSOA11CD": "lsoa11",
            "LSOA11NM": "lsoa11_name",
            "LSOA21CD": "lsoa21",
            "LSOA21NM": "lsoa21_name",
            "LAD22CD": "lad22_code",
            "LAD22NM": "lad22_name",
        }
    )
    assert df["lsoa11"].is_unique, "lookup has duplicate LSOA11 codes"
    assert df["lsoa21"].notna().all(), "lookup has missing LSOA21 codes"
    return df


def load_collisions() -> pd.DataFrame:
    usecols = [
        "collision_index",
        "collision_year",
        "collision_severity",
        "number_of_casualties",
        "number_of_vehicles",
        "date",
        "time",
        "police_force",
        "local_authority_ons_district",
        "lsoa_of_accident_location",
        "speed_limit",
        "urban_or_rural_area",
        "light_conditions",
        "weather_conditions",
        "road_surface_conditions",
        "collision_injury_based",
        "latitude",
        "longitude",
    ]
    df = pd.read_csv(
        COLLISIONS,
        usecols=usecols,
        dtype={
            "collision_index": str,
            "lsoa_of_accident_location": str,
            "local_authority_ons_district": str,
        },
        low_memory=False,
    )
    df["collision_year"] = pd.to_numeric(df["collision_year"], errors="raise").astype(int)
    assert set(df["collision_year"]).issubset(set(YEARS)), "unexpected collision year"
    assert df["collision_index"].is_unique, "duplicate collision_index"
    return df


def build() -> None:
    density = load_density()
    lookup = load_lookup()
    collisions = load_collisions()

    # LSOA field is England/Wales only. Country is taken from the LAD code prefix.
    collisions["country"] = collisions["local_authority_ons_district"].str[0]
    collisions["lsoa_original"] = (
        collisions["lsoa_of_accident_location"].fillna("").str.strip()
    )
    collisions["lsoa_valid"] = collisions["lsoa_original"].str.match(r"^[EW]\d{8}$")

    # Year-specific vintage:
    #   2021-2023 -> LSOA 2011, mapped via ONS best-fit lookup
    #   2024-2025 -> LSOA 2021, used directly
    lookup_map = lookup.set_index("lsoa11")["lsoa21"]
    is_old_vintage = collisions["collision_year"] <= 2023
    collisions["lsoa21"] = np.where(
        is_old_vintage,
        collisions["lsoa_original"].map(lookup_map),
        collisions["lsoa_original"].where(collisions["lsoa_valid"]),
    )
    collisions["lsoa_match_method"] = np.select(
        [
            ~collisions["lsoa_valid"],
            is_old_vintage & collisions["lsoa21"].notna(),
            (~is_old_vintage) & collisions["lsoa21"].notna(),
        ],
        ["missing_or_invalid", "lookup_2011_to_2021", "direct_2021"],
        default="unmapped",
    )

    # Attach density and area-level quartile.
    collisions = collisions.merge(
        density[["lsoa21", "lad_code", "lad_name", "density", "density_q"]],
        on="lsoa21",
        how="left",
        validate="many_to_one",
    )

    # Outcome and exposure variables.
    collisions["ksi"] = collisions["collision_severity"].isin([1, 2]).astype(int)
    collisions["fatal"] = collisions["collision_severity"].eq(1).astype(int)
    collisions["surface_code"] = pd.to_numeric(
        collisions["road_surface_conditions"], errors="coerce"
    )
    collisions["surface"] = collisions["surface_code"].map(SURFACE_MAP).fillna("unknown")
    collisions["weather_code"] = pd.to_numeric(
        collisions["weather_conditions"], errors="coerce"
    )
    collisions["weather"] = collisions["weather_code"].map(WEATHER_MAP).fillna("unknown")
    collisions["surface_valid"] = collisions["surface_code"].isin([1, 2, 3, 4, 5])
    collisions["weather_valid"] = collisions["weather_code"].isin([1, 2, 3, 4, 5, 6, 7, 8])
    collisions["density_valid"] = collisions["density"].notna()
    collisions["analysis_surface"] = collisions["surface_valid"]
    collisions["analysis_density"] = collisions["surface_valid"] & collisions["density_valid"]

    # Rain vs fine comparison: only codes 1 and 2/5 are comparable.
    # Other weather categories (snow, high wind, fog, other, missing) are NaN,
    # so they are not silently treated as "not rain".
    collisions["rain"] = np.where(
        collisions["weather_code"].isin([2, 5]),
        1,
        np.where(collisions["weather_code"].eq(1), 0, np.nan),
    )
    collisions["fine_no_wind"] = np.where(
        collisions["weather_code"].eq(1),
        1,
        np.where(collisions["weather_code"].isin([2, 5]), 0, np.nan),
    )

    # Keep a compact, analysis-ready column set.
    out_cols = [
        "collision_index",
        "collision_year",
        "date",
        "time",
        "country",
        "police_force",
        "local_authority_ons_district",
        "lad_code",
        "lad_name",
        "lsoa_original",
        "lsoa21",
        "lsoa_match_method",
        "density",
        "density_q",
        "collision_severity",
        "ksi",
        "fatal",
        "number_of_casualties",
        "number_of_vehicles",
        "surface_code",
        "surface",
        "weather_code",
        "weather",
        "rain",
        "fine_no_wind",
        "speed_limit",
        "urban_or_rural_area",
        "light_conditions",
        "collision_injury_based",
        "latitude",
        "longitude",
        "surface_valid",
        "weather_valid",
        "density_valid",
        "analysis_surface",
        "analysis_density",
    ]
    out = collisions[out_cols].copy()
    out.to_csv(OUT / "collisions_analysis.csv", index=False)
    density.to_csv(OUT / "lsoa_density_2021.csv", index=False)

    # Row accounting.
    flow = [
        ("all_collisions", len(out)),
        ("gb_surface_analysis", int(out["analysis_surface"].sum())),
        ("england_wales_with_density", int(out["density_valid"].sum())),
        ("density_analysis_sample", int(out["analysis_density"].sum())),
        ("scotland_surface_only", int((out["country"] == "S").sum())),
        ("surface_missing", int((~out["surface_valid"]).sum())),
        ("density_missing", int((~out["density_valid"]).sum())),
    ]
    pd.DataFrame(flow, columns=["step", "n"]).to_csv(OUT / "analysis_flow.csv", index=False)

    # Quality report.
    by_year = (
        out.groupby("collision_year")
        .agg(
            n=("collision_index", "size"),
            surface_valid=("surface_valid", "sum"),
            density_valid=("density_valid", "sum"),
            ksi=("ksi", "mean"),
            fatal=("fatal", "mean"),
        )
        .reset_index()
    )
    by_year["ksi_pct"] = (by_year["ksi"] * 100).round(3)
    by_year["fatal_pct"] = (by_year["fatal"] * 100).round(3)

    density_counts = (
        out[out["density_valid"]]
        .groupby("density_q", observed=True)
        .agg(n=("collision_index", "size"), ksi=("ksi", "mean"), fatal=("fatal", "mean"))
        .reset_index()
    )
    density_counts["ksi_pct"] = (density_counts["ksi"] * 100).round(3)
    density_counts["fatal_pct"] = (density_counts["fatal"] * 100).round(3)

    report = {
        "inputs": {
            "collisions": str(COLLISIONS.relative_to(ROOT)),
            "density": str(DENSITY.relative_to(ROOT)),
            "lookup": str(LOOKUP.relative_to(ROOT)),
        },
        "row_counts": dict(flow),
        "years": {int(r["collision_year"]): int(r["n"]) for _, r in by_year.iterrows()},
        "join_checks": {
            "e_w_rows": int(out["country"].isin(["E", "W"]).sum()),
            "e_w_with_lsoa21": int(out["lsoa21"].notna().sum()),
            "e_w_with_density": int(out["density_valid"].sum()),
            "scotland_rows_without_density": int(
                ((out["country"] == "S") & ~out["density_valid"]).sum()
            ),
            "lsoa_match_methods": out["lsoa_match_method"].value_counts().to_dict(),
            "density_quartile_lsoa_counts": density["density_q"].value_counts().sort_index().to_dict(),
        },
        "distributions": {
            "surface": out["surface"].value_counts().to_dict(),
            "weather": out["weather"].value_counts().to_dict(),
            "density_by_collision": density_counts.to_dict(orient="records"),
        },
        "by_year": by_year.to_dict(orient="records"),
    }
    (OUT / "data_quality_report.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    build()
