"""Descriptive tables and simple contingency tests."""

from __future__ import annotations

from math import sqrt

import pandas as pd
from scipy.stats import chi2_contingency
from statsmodels.stats.contingency_tables import StratifiedTable
from statsmodels.stats.proportion import proportion_confint

from . import config


def wilson_ci(k: int, n: int, alpha: float = 0.05) -> tuple[float, float]:
    """95% Wilson interval for a proportion, returned in percent."""
    low, high = proportion_confint(k, n, alpha=alpha, method="wilson")
    return 100 * low, 100 * high


def severity_by_surface(df: pd.DataFrame) -> pd.DataFrame:
    """KSI/fatal shares and Wilson intervals by road-surface category."""
    rows = []
    for surface in config.SURFACE_ORDER:
        group = df[df["surface"] == surface]
        n = len(group)
        if n == 0:
            continue
        ksi_n = int(group["ksi"].sum())
        fatal_n = int(group["fatal"].sum())
        low, high = wilson_ci(ksi_n, n)
        rows.append(
            {
                "surface": surface,
                "surface_label": config.SURFACE_LABELS[surface],
                "n": n,
                "ksi_n": ksi_n,
                "ksi_pct": 100 * ksi_n / n,
                "ksi_ci_lo": low,
                "ksi_ci_hi": high,
                "fatal_n": fatal_n,
                "fatal_pct": 100 * fatal_n / n,
                "casualties_mean": group["number_of_casualties"].mean(),
            }
        )
    return pd.DataFrame(rows)


def severity_by_density(df: pd.DataFrame) -> pd.DataFrame:
    """KSI/fatal shares by area-level population-density quartile."""
    rows = []
    for quartile in config.DENSITY_ORDER:
        group = df[df["density_q"] == quartile]
        n = len(group)
        if n == 0:
            continue
        ksi_n = int(group["ksi"].sum())
        low, high = wilson_ci(ksi_n, n)
        rows.append(
            {
                "density_q": quartile,
                "n": n,
                "median_density": group["density"].median(),
                "ksi_n": ksi_n,
                "ksi_pct": 100 * ksi_n / n,
                "ksi_ci_lo": low,
                "ksi_ci_hi": high,
                "fatal_pct": 100 * group["fatal"].mean(),
            }
        )
    return pd.DataFrame(rows)


def surface_by_density(df: pd.DataFrame) -> pd.DataFrame:
    """Dry vs wet/damp KSI shares and risk differences by density quartile."""
    subset = df[df["surface"].isin(["dry", "wet_damp"])].copy()
    rows = []
    for quartile in config.DENSITY_ORDER:
        cell = subset[subset["density_q"] == quartile]
        dry = cell[cell["surface"] == "dry"]
        wet = cell[cell["surface"] == "wet_damp"]
        if len(dry) == 0 or len(wet) == 0:
            continue
        p_dry = dry["ksi"].mean()
        p_wet = wet["ksi"].mean()
        dry_lo, dry_hi = wilson_ci(int(dry["ksi"].sum()), len(dry))
        wet_lo, wet_hi = wilson_ci(int(wet["ksi"].sum()), len(wet))
        gap = 100 * (p_wet - p_dry)
        se = sqrt(
            p_wet * (1 - p_wet) / len(wet) + p_dry * (1 - p_dry) / len(dry)
        )
        rows.append(
            {
                "density_q": quartile,
                "n_dry": len(dry),
                "n_wet": len(wet),
                "ksi_dry_pct": 100 * p_dry,
                "ksi_dry_ci_lo": dry_lo,
                "ksi_dry_ci_hi": dry_hi,
                "ksi_wet_pct": 100 * p_wet,
                "ksi_wet_ci_lo": wet_lo,
                "ksi_wet_ci_hi": wet_hi,
                "gap_pp": gap,
                "gap_ci_lo": gap - 1.96 * 100 * se,
                "gap_ci_hi": gap + 1.96 * 100 * se,
                "fatal_dry_pct": 100 * dry["fatal"].mean(),
                "fatal_wet_pct": 100 * wet["fatal"].mean(),
            }
        )
    return pd.DataFrame(rows)


def severity_by_year(df: pd.DataFrame) -> pd.DataFrame:
    """KSI and fatal shares by collision year, plus the dry/wet gap."""
    rows = []
    for year in sorted(df["collision_year"].unique()):
        cell = df[df["collision_year"] == year]
        dry = cell[cell["surface"] == "dry"]
        wet = cell[cell["surface"] == "wet_damp"]
        rows.append(
            {
                "collision_year": int(year),
                "n": len(cell),
                "ksi_pct": 100 * cell["ksi"].mean(),
                "fatal_pct": 100 * cell["fatal"].mean(),
                "gap_pp": 100 * (wet["ksi"].mean() - dry["ksi"].mean()),
            }
        )
    return pd.DataFrame(rows)


def chi_square_surface(df: pd.DataFrame) -> dict[str, float]:
    """Chi-square test of independence for KSI x surface (5 categories)."""
    table = pd.crosstab(df["surface"], df["ksi"]).reindex(
        index=config.SURFACE_ORDER, columns=[0, 1], fill_value=0
    )
    chi2, p_value, dof, _ = chi2_contingency(table.to_numpy())
    n = table.to_numpy().sum()
    cramers_v = sqrt(chi2 / (n * (min(table.shape) - 1)))
    return {
        "chi2": float(chi2),
        "df": int(dof),
        "p_value": float(p_value),
        "cramers_v": float(cramers_v),
        "n": int(n),
    }


def mantel_haenszel_wet_vs_dry(df: pd.DataFrame) -> dict[str, float]:
    """Mantel-Haenszel test for wet/damp vs dry, stratified by density quartile."""
    subset = df[df["surface"].isin(["dry", "wet_damp"])]
    tables = []
    for quartile in config.DENSITY_ORDER:
        cell = subset[subset["density_q"] == quartile]
        table = pd.crosstab(cell["surface"], cell["ksi"]).reindex(
            index=["wet_damp", "dry"], columns=[1, 0], fill_value=0
        )
        tables.append(table.to_numpy())

    stratified = StratifiedTable(tables)
    null_test = stratified.test_null_odds()
    equal_test = stratified.test_equal_odds()
    or_ci = stratified.oddsratio_pooled_confint()

    return {
        "n_strata": len(tables),
        "oddsratio_pooled": float(stratified.oddsratio_pooled),
        "or_ci_lo": float(or_ci[0]),
        "or_ci_hi": float(or_ci[1]),
        "null_chi2": float(null_test.statistic),
        "null_p_value": float(null_test.pvalue),
        "homogeneity_chi2": float(equal_test.statistic),
        "homogeneity_p_value": float(equal_test.pvalue),
    }


def wet_vs_dry_overall(df: pd.DataFrame) -> dict[str, float]:
    """Unadjusted 2x2 odds ratio and risk difference for wet/damp vs dry."""
    subset = df[df["surface"].isin(["dry", "wet_damp"])]
    wet = subset[subset["surface"] == "wet_damp"]
    dry = subset[subset["surface"] == "dry"]
    p_wet = wet["ksi"].mean()
    p_dry = dry["ksi"].mean()
    se = sqrt(p_wet * (1 - p_wet) / len(wet) + p_dry * (1 - p_dry) / len(dry))
    return {
        "n_wet": len(wet),
        "n_dry": len(dry),
        "ksi_wet_pct": 100 * p_wet,
        "ksi_dry_pct": 100 * p_dry,
        "risk_difference_pp": 100 * (p_wet - p_dry),
        "risk_difference_ci_lo": 100 * (p_wet - p_dry) - 1.96 * 100 * se,
        "risk_difference_ci_hi": 100 * (p_wet - p_dry) + 1.96 * 100 * se,
    }
