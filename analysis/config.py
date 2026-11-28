"""Project-wide constants and paths for the CISC7204 Team 05 analysis."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "processed"
OUTPUT_DIR = ROOT / "analysis" / "outputs"

COLLISIONS_PATH = DATA_DIR / "collisions_analysis.csv"
LSOA_DENSITY_PATH = DATA_DIR / "lsoa_density_2021.csv"

SURFACE_ORDER = ["dry", "wet_damp", "snow", "frost_ice", "flood"]
SURFACE_LABELS = {
    "dry": "Dry",
    "wet_damp": "Wet/damp",
    "snow": "Snow",
    "frost_ice": "Frost/ice",
    "flood": "Flood",
}
SURFACE_COLORS = {
    "dry": "#2E5E8C",
    "wet_damp": "#C26A3A",
    "snow": "#7A9E9F",
    "frost_ice": "#8C6BB1",
    "flood": "#4D9221",
}

DENSITY_ORDER = ["Q1 lowest", "Q2", "Q3", "Q4 highest"]
DENSITY_LABELS = {
    "Q1 lowest": "Q1\nlowest",
    "Q2": "Q2",
    "Q3": "Q3",
    "Q4 highest": "Q4\nhighest",
}

REFERENCE_SURFACE = "dry"
REFERENCE_DENSITY = "Q1 lowest"

# Model covariates are deliberately limited to variables available at collision
# level and plausibly upstream of severity. Police force is used for clustering,
# not as a fixed effect (44 levels would add many nuisance parameters).
MODEL_COVARIATES = [
    "C(collision_year)",
    "C(collision_injury_based)",
    "C(urban_or_rural_area)",
    "C(speed_limit)",
    "C(light_conditions)",
]

PRIMARY_FORMULA = (
    "ksi ~ C(surface, Treatment(reference='dry')) * "
    "C(density_q, Treatment(reference='Q1 lowest')) + "
    + " + ".join(MODEL_COVARIATES)
)

# Minimal adjustment: year and reporting system only. Speed, light and
# urban/rural are potentially downstream of weather/surface, so this version
# helps separate a conditional road-environment association from a broader
# (possibly over-adjusted) estimate.
MINIMAL_FORMULA = (
    "ksi ~ C(surface, Treatment(reference='dry')) * "
    "C(density_q, Treatment(reference='Q1 lowest')) + "
    "C(collision_year) + C(collision_injury_based)"
)

WEATHER_FORMULA = (
    "ksi ~ rain * C(density_q, Treatment(reference='Q1 lowest')) + "
    + " + ".join(MODEL_COVARIATES)
)

LAD_FORMULA = (
    "ksi ~ C(surface, Treatment(reference='dry')) * "
    "C(lad_density_q, Treatment(reference='Q1 lowest')) + "
    + " + ".join(MODEL_COVARIATES)
)

# Rows with these sentinel values are excluded from the model frame only;
# descriptive tables retain them and report the row accounting.
INVALID_SPEED_LIMIT = -1
INVALID_LIGHT = -1
INVALID_URBAN_RURAL = -1
