"""Run the full CISC7204 Team 05 analysis and write the output tables/figures.

Usage (CSP interpreter):
    C:\\Users\\Lenovo\\.conda\\envs\\CSP\\python.exe -m analysis.run_analysis

The script is deliberately linear: load -> describe -> test -> model -> sensitivity
-> figures -> summary. Every table is written to analysis/outputs/.
"""

from __future__ import annotations

import json
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels
import scipy

from . import config, data, descriptive, figures, models


def _p(value: float) -> str:
    if pd.isna(value):
        return "NA"
    return "< 0.001" if value < 0.001 else f"{value:.3f}"


def _save(df: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    print(f"wrote {path.relative_to(config.ROOT)} ({len(df):,} rows)")


def _save_text(text: str, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    print(f"wrote {path.relative_to(config.ROOT)}")


def main() -> None:
    out = config.OUTPUT_DIR
    out.mkdir(parents=True, exist_ok=True)
    print("Loading processed collision data...")
    collisions = data.load_collisions()
    density_table = data.load_lsoa_density()
    collisions = data.add_lad_density(collisions, density_table)
    frames = data.prepare_frames(collisions)

    flow = data.sample_flow(frames)
    surface_table = descriptive.severity_by_surface(frames.surface)
    density_table_summary = descriptive.severity_by_density(frames.density)
    surface_density_table = descriptive.surface_by_density(frames.density_surface)
    year_table = descriptive.severity_by_year(frames.surface)
    chi = descriptive.chi_square_surface(frames.surface)
    mh = descriptive.mantel_haenszel_wet_vs_dry(frames.density_surface)
    overall_wet = descriptive.wet_vs_dry_overall(frames.density_surface)

    _save(flow, out / "table01_sample_flow.csv")
    _save(surface_table, out / "table02_surface_severity.csv")
    _save(density_table_summary, out / "table03_density_severity.csv")
    _save(surface_density_table, out / "table04_surface_by_density.csv")
    _save(year_table, out / "table05_by_year.csv")
    _save(
        pd.DataFrame(
            [
                {"test": "chi-square surface x KSI", **chi},
                {"test": "Mantel-Haenszel wet/dry by density", **mh},
                {"test": "Wet vs dry overall", **overall_wet},
            ]
        ),
        out / "table06_tests.csv",
    )

    print("Fitting primary logistic model...")
    primary = models.fit_logit(frames.model, config.PRIMARY_FORMULA)
    primary_coef = models.tidy_coefficients(primary)
    primary_diag = models.model_diagnostics(primary)
    primary_risk = models.adjusted_risk_difference(
        primary,
        frames.model,
        exposure_col="surface",
        exposed="wet_damp",
        reference="dry",
        group_col="density_q",
    )
    primary_int = models.interaction_table(primary, "wet_damp")
    primary_wald = models.interaction_wald(primary, "wet_damp")
    _save(primary_coef, out / "table07_primary_coefficients.csv")
    _save(primary_risk, out / "table08_adjusted_risk.csv")
    _save(primary_int, out / "table09_primary_interactions.csv")
    _save_text(primary.summary().as_text(), out / "primary_model_summary.txt")

    print("Fitting minimal-adjustment sensitivity model...")
    minimal = models.fit_logit(frames.model, config.MINIMAL_FORMULA)
    minimal_risk = models.adjusted_risk_difference(
        minimal,
        frames.model,
        exposure_col="surface",
        exposed="wet_damp",
        reference="dry",
        group_col="density_q",
    )
    minimal_wald = models.interaction_wald(minimal, "wet_damp")
    _save(minimal_risk, out / "table09b_minimal_adjusted_risk.csv")
    _save_text(minimal.summary().as_text(), out / "minimal_model_summary.txt")

    # Crude -> minimal -> full comparison of the wet/dry risk difference.
    comparison = pd.DataFrame(
        {
            "density_q": config.DENSITY_ORDER,
            "crude_pp": surface_density_table.set_index("density_q")
            .loc[config.DENSITY_ORDER, "gap_pp"]
            .to_numpy(),
            "minimal_adjusted_pp": minimal_risk.set_index("group")
            .loc[config.DENSITY_ORDER, "risk_difference_pp"]
            .to_numpy(),
            "full_adjusted_pp": primary_risk.set_index("group")
            .loc[config.DENSITY_ORDER, "risk_difference_pp"]
            .to_numpy(),
            "minimal_ci_lo": minimal_risk.set_index("group")
            .loc[config.DENSITY_ORDER, "risk_difference_ci_lo"]
            .to_numpy(),
            "minimal_ci_hi": minimal_risk.set_index("group")
            .loc[config.DENSITY_ORDER, "risk_difference_ci_hi"]
            .to_numpy(),
            "full_ci_lo": primary_risk.set_index("group")
            .loc[config.DENSITY_ORDER, "risk_difference_ci_lo"]
            .to_numpy(),
            "full_ci_hi": primary_risk.set_index("group")
            .loc[config.DENSITY_ORDER, "risk_difference_ci_hi"]
            .to_numpy(),
        }
    )
    _save(comparison, out / "table14_risk_difference_comparison.csv")

    print("Fitting robustness models...")
    weather_model = models.fit_logit(frames.weather, config.WEATHER_FORMULA)
    weather_risk = models.adjusted_risk_difference(
        weather_model,
        frames.weather,
        exposure_col="rain",
        exposed=1,
        reference=0,
        group_col="density_q",
    )
    weather_int = models.interaction_table(weather_model, "rain")
    weather_wald = models.interaction_wald(weather_model, "rain")

    injury_model = models.fit_logit(frames.injury_based, config.PRIMARY_FORMULA)
    injury_int = models.interaction_table(injury_model, "wet_damp")
    injury_wald = models.interaction_wald(injury_model, "wet_damp")

    lad_model = models.fit_logit(frames.lad, config.LAD_FORMULA)
    lad_risk = models.adjusted_risk_difference(
        lad_model,
        frames.lad,
        exposure_col="surface",
        exposed="wet_damp",
        reference="dry",
        group_col="lad_density_q",
    )
    lad_int = models.interaction_table(lad_model, "wet_damp")
    lad_wald = models.interaction_wald(lad_model, "wet_damp")

    _save(weather_risk, out / "table10_weather_adjusted_risk.csv")
    _save(injury_int, out / "table11_injury_based_interactions.csv")
    _save(lad_risk, out / "table12_lad_adjusted_risk.csv")

    robustness_rows = []
    for label, table, wald in [
        ("Primary (LSOA density)", primary_int, primary_wald),
        ("Injury-based subsample", injury_int, injury_wald),
        ("LAD density (MAUP check)", lad_int, lad_wald),
        ("Weather-defined rain", weather_int, weather_wald),
    ]:
        for _, row in table.iterrows():
            robustness_rows.append(
                {
                    "model": label,
                    "term": row["term"],
                    "or": row["or"],
                    "or_ci_lo": row["or_ci_lo"],
                    "or_ci_hi": row["or_ci_hi"],
                    "p_value": row["p_value"],
                    "joint_wald_chi2": wald["chi2"],
                    "joint_wald_p": wald["p_value"],
                }
            )
    _save(pd.DataFrame(robustness_rows), out / "table13_robustness_interactions.csv")

    print("Creating figures...")
    figures.plot_surface_ksi(surface_table, out / "fig01_surface_ksi.png")
    figures.plot_surface_by_density(surface_density_table, out / "fig02_surface_by_density.png")
    figures.plot_adjusted_risk(primary_risk, out / "fig03_adjusted_risk.png")
    figures.plot_interaction_forest(primary_int, out / "fig04_interaction_forest.png")

    manifest = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "python": sys.version,
        "platform": platform.platform(),
        "pandas": pd.__version__,
        "numpy": np.__version__,
        "scipy": scipy.__version__,
        "statsmodels": statsmodels.__version__,
        "inputs": {
            "collisions": str(config.COLLISIONS_PATH.relative_to(config.ROOT)),
            "lsoa_density": str(config.LSOA_DENSITY_PATH.relative_to(config.ROOT)),
        },
        "samples": flow.set_index("sample")["n"].to_dict(),
        "primary_model": primary_diag,
        "primary_interaction_wald": primary_wald,
    }
    (out / "analysis_manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    write_summary(
        out=out,
        flow=flow,
        surface_table=surface_table,
        density_table=density_table_summary,
        surface_density_table=surface_density_table,
        chi=chi,
        mh=mh,
        overall_wet=overall_wet,
        primary_diag=primary_diag,
        primary_wald=primary_wald,
        primary_risk=primary_risk,
        minimal_risk=minimal_risk,
        minimal_wald=minimal_wald,
        weather_risk=weather_risk,
        injury_wald=injury_wald,
        lad_wald=lad_wald,
        weather_wald=weather_wald,
    )

    print("\nDone. Key results:")
    print(f"  GB surface sample: {len(frames.surface):,}")
    print(f"  Density model sample: {len(frames.model):,}")
    print(f"  Chi-square p: {_p(chi['p_value'])}; Cramer's V: {chi['cramers_v']:.4f}")
    print(f"  MH wet/dry OR: {mh['oddsratio_pooled']:.3f} ({mh['or_ci_lo']:.3f}-{mh['or_ci_hi']:.3f})")
    print(f"  Primary interaction joint p: {_p(primary_wald['p_value'])}")
    print(f"  Outputs: {out}")


def write_summary(
    *,
    out: Path,
    flow: pd.DataFrame,
    surface_table: pd.DataFrame,
    density_table: pd.DataFrame,
    surface_density_table: pd.DataFrame,
    chi: dict,
    mh: dict,
    overall_wet: dict,
    primary_diag: dict,
    primary_wald: dict,
    primary_risk: pd.DataFrame,
    minimal_risk: pd.DataFrame,
    minimal_wald: dict,
    weather_risk: pd.DataFrame,
    injury_wald: dict,
    lad_wald: dict,
    weather_wald: dict,
) -> None:
    """Write a human-readable findings summary with the key numbers."""
    dry = surface_table.loc[surface_table["surface"] == "dry"].iloc[0]
    wet = surface_table.loc[surface_table["surface"] == "wet_damp"].iloc[0]
    q1 = density_table.loc[density_table["density_q"] == "Q1 lowest"].iloc[0]
    q4 = density_table.loc[density_table["density_q"] == "Q4 highest"].iloc[0]

    lines = [
        "# Analysis Summary — CISC7204 Team 05",
        "",
        "Generated by `analysis/run_analysis.py`. All numbers are reproducible from",
        "`data/processed/collisions_analysis.csv`.",
        "",
        "## Samples",
        "",
        f"- All collisions: **{int(flow.iloc[0]['n']):,}**",
        f"- GB surface sample: **{flow.loc[flow['sample'].str.startswith('With valid road-surface'), 'n'].iloc[0]:,}**",
        f"- Density model sample: **{flow.loc[flow['sample'].str.startswith('Valid model covariates'), 'n'].iloc[0]:,}**",
        "",
        "## Surface",
        "",
        f"- Dry: KSI **{dry.ksi_pct:.2f}%** (95% CI {dry.ksi_ci_lo:.2f}–{dry.ksi_ci_hi:.2f}), fatal {dry.fatal_pct:.2f}%.",
        f"- Wet/damp: KSI **{wet.ksi_pct:.2f}%** (95% CI {wet.ksi_ci_lo:.2f}–{wet.ksi_ci_hi:.2f}), fatal {wet.fatal_pct:.2f}%.",
        f"- Unadjusted wet–dry risk difference (England and Wales): **{overall_wet['risk_difference_pp']:+.2f} pp** "
        f"(95% CI {overall_wet['risk_difference_ci_lo']:+.2f} to {overall_wet['risk_difference_ci_hi']:+.2f}).",
        f"- Chi-square p {_p(chi['p_value'])}; Cramér's V = {chi['cramers_v']:.4f}.",
        f"- Mantel–Haenszel OR (wet/dry, stratified by density) = **{mh['oddsratio_pooled']:.3f}** "
        f"(95% CI {mh['or_ci_lo']:.3f}–{mh['or_ci_hi']:.3f}); homogeneity p {_p(mh['homogeneity_p_value'])}.",
        "",
        "## Density",
        "",
        f"- Q1 lowest: KSI **{q1.ksi_pct:.2f}%**; Q4 highest: KSI **{q4.ksi_pct:.2f}%**.",
        f"- Descriptive gradient: Q1 − Q4 = **{q1.ksi_pct - q4.ksi_pct:+.2f} pp** (lower density has higher KSI).",
        "",
        "## Surface × density",
        "",
    ]
    for _, row in surface_density_table.iterrows():
        lines.append(
            f"- {row.density_q}: dry {row.ksi_dry_pct:.2f}% vs wet/damp {row.ksi_wet_pct:.2f}%; "
            f"gap **{row.gap_pp:+.2f} pp** (95% CI {row.gap_ci_lo:+.2f} to {row.gap_ci_hi:+.2f})."
        )
    lines += [
        "",
        "## Primary model",
        "",
        f"- n = {primary_diag['n']:,}; pseudo-R² = {primary_diag['pseudo_r2']:.4f}; "
        f"condition number = {primary_diag['condition_number']:.1f}.",
        f"- Joint Wald test for wet/damp × density interaction: χ² = {primary_wald['chi2']:.2f}, "
        f"df = {primary_wald['df']}, p {_p(primary_wald['p_value'])}.",
        "",
        "Adjusted risk difference (wet/damp minus dry), by density quartile:",
        "",
    ]
    for _, row in primary_risk.iterrows():
        lines.append(
            f"- {row.group}: **{row.risk_difference_pp:+.2f} pp** "
            f"(95% CI {row.risk_difference_ci_lo:+.2f} to {row.risk_difference_ci_hi:+.2f}); "
            f"n = {row.n:,}."
        )
    lines += [
        "",
        "## Crude vs adjusted",
        "",
        "The wet/damp minus dry risk difference changes with adjustment. Speed limit,",
        "light and urban/rural are potentially downstream of weather and surface, so",
        "the full model is a conditional road-environment association, not a total effect.",
        "",
    ]
    crude = surface_density_table.set_index("density_q")
    minimal = minimal_risk.set_index("group")
    full = primary_risk.set_index("group")
    for quartile in config.DENSITY_ORDER:
        lines.append(
            f"- {quartile}: crude **{crude.loc[quartile, 'gap_pp']:+.2f} pp**; "
            f"minimal adjustment **{minimal.loc[quartile, 'risk_difference_pp']:+.2f} pp**; "
            f"full adjustment **{full.loc[quartile, 'risk_difference_pp']:+.2f} pp**."
        )
    lines += [
        "",
        f"Minimal-adjustment interaction p: {_p(minimal_wald['p_value'])}.",
        "",
        "## Robustness",
        "",
        f"- Injury-based subsample interaction p: {_p(injury_wald['p_value'])}.",
        f"- LAD-density interaction p: {_p(lad_wald['p_value'])}.",
        f"- Weather-defined rain interaction p: {_p(weather_wald['p_value'])}.",
        "",
        "Weather-defined adjusted risk difference (rain minus fine), by density quartile:",
        "",
    ]
    for _, row in weather_risk.iterrows():
        lines.append(
            f"- {row.group}: **{row.risk_difference_pp:+.2f} pp** "
            f"(95% CI {row.risk_difference_ci_lo:+.2f} to {row.risk_difference_ci_hi:+.2f})."
        )
    lines += [
        "",
        "## Data and code decision",
        "",
        "- No additional dataset is required for the stated question: the collision",
        "  file already supplies outcome, surface, weather and road-environment",
        "  covariates, and ONS LSOA density supplies the effect modifier.",
        "- The code adds a minimal-adjustment model (year + reporting only) because",
        "  speed, light and urban/rural may be downstream of weather and surface;",
        "  this prevents the full model from being read as a total effect.",
        "- The LAD-density model is retained as a MAUP sensitivity check, and the",
        "  weather-defined model as a definition-robustness check.",
        "- No traffic-volume denominator was added: it would change the question from",
        "  severity composition to collision risk per vehicle-kilometre.",
        "",
        "## Interpretation guardrails",
        "",
        "- These are observational associations among reported collisions, not causal effects.",
        "- Density is a proxy for exposure and urbanisation, not vehicle-kilometres travelled.",
        "- The 2021–2023 LSOA 2011 codes are harmonised to LSOA 2021; this is validated but approximate.",
        "- Scotland is excluded from the density analysis because the LSOA field is empty there.",
        "- `collision_injury_based` changes the severity mix across years and is included in the model.",
        "",
    ]
    _save_text("\n".join(lines), out / "results_summary.md")


if __name__ == "__main__":
    main()
