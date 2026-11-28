"""Load, validate and prepare the analysis frames.

The processed collision table is the single source of truth. This module makes
the row accounting explicit so the notebook and the written findings can use
the same numbers.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from . import config


@dataclass(frozen=True)
class AnalysisFrames:
    """Analysis samples used by the descriptive and modelling modules."""

    all_collisions: pd.DataFrame
    surface: pd.DataFrame
    density: pd.DataFrame
    density_surface: pd.DataFrame
    model: pd.DataFrame
    weather: pd.DataFrame
    injury_based: pd.DataFrame
    lad: pd.DataFrame


def _read_csv(path: Path, **kwargs) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"Missing input: {path}")
    return pd.read_csv(path, **kwargs)


def load_collisions() -> pd.DataFrame:
    """Load the processed collision table with stable dtypes."""
    df = _read_csv(
        config.COLLISIONS_PATH,
        dtype={
            "collision_index": str,
            "lsoa_original": str,
            "lsoa21": str,
            "lad_code": str,
            "local_authority_ons_district": str,
            "surface": str,
            "weather": str,
            "density_q": str,
            "lsoa_match_method": str,
        },
        low_memory=False,
    )
    integer_columns = [
        "collision_year",
        "ksi",
        "fatal",
        "collision_severity",
        "collision_injury_based",
        "speed_limit",
        "urban_or_rural_area",
        "light_conditions",
    ]
    for column in integer_columns:
        df[column] = pd.to_numeric(df[column], errors="raise").astype("int64")
    for column in ["density", "rain", "fine_no_wind"]:
        df[column] = pd.to_numeric(df[column], errors="coerce")
    df["date"] = pd.to_datetime(df["date"], dayfirst=True, errors="coerce")
    return df


def load_lsoa_density() -> pd.DataFrame:
    """Load the ONS LSOA density table used for the LAD sensitivity check."""
    df = _read_csv(
        config.LSOA_DENSITY_PATH,
        dtype={"lsoa21": str, "lad_code": str, "density_q": str},
    )
    for column in ["area_sq_km", "population_mid2024", "density"]:
        df[column] = pd.to_numeric(df[column], errors="raise")
    return df


def add_lad_density(collisions: pd.DataFrame, lsoa: pd.DataFrame) -> pd.DataFrame:
    """Attach LAD-level population density, used as a MAUP sensitivity check.

    LAD density is total population divided by total LSOA area. Quartiles are
    assigned by rank so the four groups remain equal-sized even if two LADs have
    identical density.
    """
    lad = (
        lsoa.groupby(["lad_code", "lad_name"], as_index=False)
        .agg(population=("population_mid2024", "sum"), area_sq_km=("area_sq_km", "sum"))
    )
    lad["lad_density"] = lad["population"] / lad["area_sq_km"]
    lad["lad_density_q"] = pd.qcut(
        lad["lad_density"].rank(method="first"),
        q=4,
        labels=config.DENSITY_ORDER,
    )
    lad["lad_density_q"] = lad["lad_density_q"].astype(str)
    return collisions.merge(
        lad[["lad_code", "lad_density", "lad_density_q"]],
        on="lad_code",
        how="left",
        validate="many_to_one",
    )


def _as_ordered(df: pd.DataFrame) -> pd.DataFrame:
    """Convert string categories to ordered pandas categories for plots/models."""
    out = df.copy()
    out["surface"] = pd.Categorical(
        out["surface"], categories=config.SURFACE_ORDER, ordered=True
    )
    out["density_q"] = pd.Categorical(
        out["density_q"], categories=config.DENSITY_ORDER, ordered=True
    )
    if "lad_density_q" in out.columns:
        out["lad_density_q"] = pd.Categorical(
            out["lad_density_q"], categories=config.DENSITY_ORDER, ordered=True
        )
    return out


def prepare_frames(collisions: pd.DataFrame) -> AnalysisFrames:
    """Build the nested analysis samples and check their invariants."""
    if len(collisions) != 513_801:
        raise ValueError(f"Expected 513,801 collisions, got {len(collisions):,}")
    if collisions["collision_index"].duplicated().any():
        raise ValueError("Duplicate collision_index values")
    if not set(collisions["ksi"].unique()).issubset({0, 1}):
        raise ValueError("ksi must be binary")

    surface = collisions.loc[collisions["analysis_surface"]].copy()
    density = collisions.loc[collisions["density_valid"]].copy()
    density_surface = collisions.loc[collisions["analysis_density"]].copy()
    surface = _as_ordered(surface)
    density = _as_ordered(density)
    density_surface = _as_ordered(density_surface)

    # Model frame: valid outcome, surface, density and all model covariates.
    model = density_surface.dropna(
        subset=[
            "ksi",
            "surface",
            "density_q",
            "collision_year",
            "collision_injury_based",
            "urban_or_rural_area",
            "speed_limit",
            "light_conditions",
        ]
    ).copy()
    model = model[
        (model["speed_limit"] != config.INVALID_SPEED_LIMIT)
        & (model["light_conditions"] != config.INVALID_LIGHT)
        & (model["urban_or_rural_area"] != config.INVALID_URBAN_RURAL)
    ].copy()
    model = _as_ordered(model)

    weather = model.loc[model["rain"].notna()].copy()
    injury_based = model.loc[model["collision_injury_based"] == 1].copy()
    lad = model.loc[model["lad_density_q"].notna()].copy()

    if not len(surface) == 503_553:
        raise ValueError(f"Unexpected GB surface sample: {len(surface):,}")
    if not len(density) == 493_214:
        raise ValueError(f"Unexpected E&W density sample: {len(density):,}")
    if not len(density_surface) == 482_971:
        raise ValueError(f"Unexpected surface-valid density sample: {len(density_surface):,}")
    if not len(model) > 480_000:
        raise ValueError(f"Model sample unexpectedly small: {len(model):,}")

    return AnalysisFrames(
        all_collisions=collisions,
        surface=surface,
        density=density,
        density_surface=density_surface,
        model=model,
        weather=weather,
        injury_based=injury_based,
        lad=lad,
    )


def sample_flow(frames: AnalysisFrames) -> pd.DataFrame:
    """Return the row-accounting table used in the notebook and findings."""
    rows = [
        ("All reported collisions, 2021-2025", len(frames.all_collisions)),
        ("With valid road-surface code (GB surface sample)", len(frames.surface)),
        ("England & Wales with density attached", len(frames.density)),
        ("Surface-valid density sample", len(frames.density_surface)),
        ("Valid model covariates (density model sample)", len(frames.model)),
        ("Weather-defined robustness sample", len(frames.weather)),
        ("Injury-based reporting subsample", len(frames.injury_based)),
        ("Local-authority density sample", len(frames.lad)),
        ("Scotland rows (surface only)", int((frames.all_collisions["country"] == "S").sum())),
        (
            "Rows excluded for surface -1/9",
            int((~frames.all_collisions["surface_valid"]).sum()),
        ),
        (
            "Rows without density (Scotland + invalid LSOA)",
            int((~frames.all_collisions["density_valid"]).sum()),
        ),
    ]
    return pd.DataFrame(rows, columns=["sample", "n"])


def density_quartile_reference(frames: AnalysisFrames) -> pd.DataFrame:
    """Median density and collision counts by area-level density quartile."""
    density = frames.density.copy()
    summary = (
        density.groupby("density_q", observed=True)
        .agg(
            n_collisions=("collision_index", "size"),
            median_density=("density", "median"),
            min_density=("density", "min"),
            max_density=("density", "max"),
            ksi=("ksi", "mean"),
            fatal=("fatal", "mean"),
        )
        .reset_index()
    )
    summary["ksi_pct"] = summary["ksi"] * 100
    summary["fatal_pct"] = summary["fatal"] * 100
    return summary.drop(columns=["ksi", "fatal"])
