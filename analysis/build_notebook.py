"""Build the narrative analysis notebook.

Run with the CSP interpreter, then execute it with nbconvert:
    python analysis/build_notebook.py
    jupyter nbconvert --to notebook --execute --inplace \
        --ExecutePreprocessor.kernel_name=csp \
        --ExecutePreprocessor.timeout=600 \
        analysis/team05_analysis.ipynb
"""

from __future__ import annotations

from pathlib import Path

import nbformat as nbf

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "analysis" / "team05_analysis.ipynb"

cells = []


def md(text: str) -> None:
    cells.append(nbf.v4.new_markdown_cell(text.strip()))


def code(text: str) -> None:
    cells.append(nbf.v4.new_code_cell(text.strip()))


md(
    """
# CISC7204 Team 05 — Road surface, density and collision severity

**Question.** In Great Britain, 2021–2025, is the KSI (fatal or serious) share of
reported collisions higher on wet/snowy/icy/flooded surfaces than on dry
surfaces, and does the surface gap vary across population-density quartiles?

This notebook uses the processed dataset and the reusable functions in
`analysis/`. It is the readable narrative version; `analysis/run_analysis.py`
is the batch pipeline that writes all tables and figures.
"""
)

code(
    """
import sys
from pathlib import Path

PROJECT_ROOT = Path.cwd()
if PROJECT_ROOT.name in {"analysis", "notebooks"}:
    PROJECT_ROOT = PROJECT_ROOT.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd
from IPython.display import display, Image, Markdown

from analysis import config, data, descriptive, models, figures

pd.set_option("display.max_columns", 40)
pd.set_option("display.width", 180)
pd.set_option("display.float_format", lambda x: f"{x:,.3f}")
print("Project root:", PROJECT_ROOT)
"""
)

md(
    """
## 1. Load and validate the analysis table

The processed table has 513,801 rows and explicit flags for the GB surface
sample and the England & Wales density sample. `prepare_frames` checks the
row counts and builds the nested samples used below.
"""
)

code(
    """
collisions = data.load_collisions()
lsoa = data.load_lsoa_density()
collisions = data.add_lad_density(collisions, lsoa)
frames = data.prepare_frames(collisions)

flow = data.sample_flow(frames)
display(flow)
"""
)

md(
    """
## 2. Surface descriptives

Crude KSI and fatal shares by the five recorded surface categories in Great
Britain. The intervals are 95% Wilson intervals.
"""
)

code(
    """
surface_table = descriptive.severity_by_surface(frames.surface)
display(surface_table.round(3))
"""
)

md(
    """
## 3. Density descriptives

Density quartiles are defined over LSOAs (8,918 per quartile), not over
collisions. The table uses all England & Wales collisions with a density value.
"""
)

code(
    """
density_table = descriptive.severity_by_density(frames.density)
display(density_table.round(3))
"""
)

md(
    """
## 4. Surface × density

The crude dry-vs-wet gap by density quartile. This is the descriptive pattern
that motivates the interaction model; it is not adjusted for road environment.
"""
)

code(
    """
surface_density = descriptive.surface_by_density(frames.density_surface)
display(surface_density.round(3))
"""
)

md(
    """
## 5. Simple tests

- Chi-square test for KSI × surface (5 categories).
- Mantel–Haenszel test for wet/damp vs dry, stratified by density quartile.
- Overall unadjusted wet/dry risk difference in England & Wales.

Large-n p-values are not the main result; effect sizes and intervals are.
"""
)

code(
    """
chi = descriptive.chi_square_surface(frames.surface)
mh = descriptive.mantel_haenszel_wet_vs_dry(frames.density_surface)
overall = descriptive.wet_vs_dry_overall(frames.density_surface)

tests = pd.DataFrame(
    [
        {"test": "Chi-square surface x KSI", **chi},
        {"test": "Mantel-Haenszel wet/dry by density", **mh},
        {"test": "Wet vs dry overall (E&W)", **overall},
    ]
)
display(tests.round(4))
"""
)

md(
    """
## 6. Primary logistic model

KSI is modelled on surface × density quartile, year, injury-based reporting,
urban/rural, speed limit and light conditions. Standard errors are clustered by
police force. The key quantities are the interaction Wald test and the adjusted
risk differences (percentage points), not only the odds ratios.
"""
)

code(
    """
primary = models.fit_logit(frames.model, config.PRIMARY_FORMULA)
primary_diag = models.model_diagnostics(primary)
display(pd.DataFrame([primary_diag]).T)

primary_int = models.interaction_table(primary, "wet_damp")
display(primary_int.round(3))
print("Joint interaction Wald:", models.interaction_wald(primary, "wet_damp"))
"""
)

code(
    """
primary_risk = models.adjusted_risk_difference(
    primary,
    frames.model,
    exposure_col="surface",
    exposed="wet_damp",
    reference="dry",
    group_col="density_q",
)
display(primary_risk.round(3))
"""
)

md(
    """
## 7. Crude vs minimal vs full adjustment

Speed, light and urban/rural may be downstream of weather and surface. The
minimal model adjusts only for year and reporting system; the full model adds
the road-environment covariates. Comparing them prevents the full model from
being read as a total causal effect.
"""
)

code(
    """
minimal = models.fit_logit(frames.model, config.MINIMAL_FORMULA)
minimal_risk = models.adjusted_risk_difference(
    minimal,
    frames.model,
    exposure_col="surface",
    exposed="wet_damp",
    reference="dry",
    group_col="density_q",
)

crude = surface_density.set_index("density_q")
minimum = minimal_risk.set_index("group")
full = primary_risk.set_index("group")
comparison = pd.DataFrame(
    {
        "crude_pp": crude.loc[config.DENSITY_ORDER, "gap_pp"].to_numpy(),
        "minimal_adjusted_pp": minimum.loc[config.DENSITY_ORDER, "risk_difference_pp"].to_numpy(),
        "full_adjusted_pp": full.loc[config.DENSITY_ORDER, "risk_difference_pp"].to_numpy(),
        "minimal_ci_lo": minimum.loc[config.DENSITY_ORDER, "risk_difference_ci_lo"].to_numpy(),
        "minimal_ci_hi": minimum.loc[config.DENSITY_ORDER, "risk_difference_ci_hi"].to_numpy(),
        "full_ci_lo": full.loc[config.DENSITY_ORDER, "risk_difference_ci_lo"].to_numpy(),
        "full_ci_hi": full.loc[config.DENSITY_ORDER, "risk_difference_ci_hi"].to_numpy(),
    },
    index=config.DENSITY_ORDER,
)
display(comparison.round(3))
print("Minimal-adjustment interaction:", models.interaction_wald(minimal, "wet_damp"))
"""
)

md(
    """
## 8. Robustness

- **Weather-defined rain** (codes 1 vs 2/5) instead of surface code.
- **Injury-based subsample** only, to address the reporting-system change.
- **LAD-level density** instead of LSOA density, as a MAUP check.
"""
)

code(
    """
weather = models.fit_logit(frames.weather, config.WEATHER_FORMULA)
weather_risk = models.adjusted_risk_difference(
    weather, frames.weather, exposure_col="rain", exposed=1, reference=0, group_col="density_q"
)
display(weather_risk.round(3))
display(models.interaction_table(weather, "rain").round(3))
"""
)

code(
    """
injury = models.fit_logit(frames.injury_based, config.PRIMARY_FORMULA)
display(models.interaction_table(injury, "wet_damp").round(3))
print("Injury-based interaction:", models.interaction_wald(injury, "wet_damp"))
"""
)

code(
    """
lad = models.fit_logit(frames.lad, config.LAD_FORMULA)
lad_risk = models.adjusted_risk_difference(
    lad, frames.lad, exposure_col="surface", exposed="wet_damp", reference="dry", group_col="lad_density_q"
)
display(lad_risk.round(3))
print("LAD-density interaction:", models.interaction_wald(lad, "wet_damp"))
"""
)

md(
    """
## 9. Figures

The notebook regenerates the same four figures as the batch pipeline.
"""
)

code(
    """
figures.plot_surface_ksi(surface_table, config.OUTPUT_DIR / "fig01_surface_ksi.png")
figures.plot_surface_by_density(surface_density, config.OUTPUT_DIR / "fig02_surface_by_density.png")
figures.plot_adjusted_risk(primary_risk, config.OUTPUT_DIR / "fig03_adjusted_risk.png")
figures.plot_interaction_forest(primary_int, config.OUTPUT_DIR / "fig04_interaction_forest.png")
display(Image(filename=str(config.OUTPUT_DIR / "fig01_surface_ksi.png"), alt="Figure 1: KSI share by road-surface condition"))
display(Image(filename=str(config.OUTPUT_DIR / "fig02_surface_by_density.png"), alt="Figure 2: KSI share by surface and density quartile"))
display(Image(filename=str(config.OUTPUT_DIR / "fig03_adjusted_risk.png"), alt="Figure 3: adjusted wet-minus-dry risk difference"))
display(Image(filename=str(config.OUTPUT_DIR / "fig04_interaction_forest.png"), alt="Figure 4: wet-by-density interaction odds ratios"))
"""
)

md(
    """
### Figure 1 — Crude KSI share by recorded road-surface condition

**01 Effective visual design.** The chart uses a zero baseline, a single ordered
y-axis, direct category labels, count annotations and 95% Wilson intervals. It
avoids 3D effects, unnecessary gridlines and colour-only encoding; the surface
labels carry the meaning even if the figure is printed in greyscale.

**02 Is it truthful?** It shows all five recorded surface categories, the
denominator for each bar, and uncertainty intervals. It does not claim that the
differences are causal or that they survive adjustment for road environment.
Where intervals overlap, the figure does not imply a clear ranking.

**03 Is it functional?** A reader can compare the KSI share across categories
and see that wet/damp and flood are higher than dry, while snow and frost/ice
are lower. The chart answers the descriptive part of the question directly.

**04 Is it beautiful?** The palette is restrained, the typography is consistent,
and the annotations sit above the intervals rather than on top of them. The
figure is clean without being decorative.

**05 Is it insightful?** The main insight is that the crude differences are
modest (about 1–3 percentage points) and that the flood category is based on a
small n. This motivates adjustment and uncertainty reporting rather than a
simple "wet roads are dangerous" headline.
"""
)

md(
    """
### Figure 2 — Crude KSI share by surface and density quartile

**01 Effective visual design.** Two series are shown on a common y-axis with
95% intervals, ordered quartiles and a direct legend. The x-axis is categorical
and ordered from lowest to highest density; the y-axis starts at 0 to avoid
exaggerating the gap.

**02 Is it truthful?** The figure is explicitly labelled as crude and is limited
to England and Wales, dry vs wet/damp, and area-level density quartiles. It
shows intervals and does not adjust for speed, light or urban/rural. The caption
should state those limits.

**03 Is it functional?** The crossing lines make the non-monotonic pattern
visible: wet/damp is lower than dry in Q1, higher in Q2–Q3, and close to dry in
Q4. That is exactly the interaction the model needs to test.

**04 Is it beautiful?** The two-colour palette is consistent with the other
figures, the grid is light, and the labels are readable. There is no chartjunk.

**05 Is it insightful?** The insight is not "wet is worse"; it is that the
surface gap changes sign across density quartiles. This is the empirical reason
the research question asks whether the gap *varies*, not whether it is uniformly
larger.
"""
)

md(
    """
### Figure 3 — Adjusted wet/damp minus dry KSI risk difference

**01 Effective visual design.** The figure uses a zero reference line, one point
per density quartile, 95% confidence intervals and a y-axis in percentage
points. A dot-and-interval plot is appropriate because the estimand is a
difference, not a count.

**02 Is it truthful?** The estimates are model-adjusted, cluster-robust and shown
with intervals; the zero line makes the direction of the difference explicit.
The figure does not claim causality: speed, light and urban/rural may be
downstream of weather and surface, so the estimate is a conditional
road-environment association, not a total effect.

**03 Is it functional?** A reader can see both magnitude and uncertainty: Q1 is
clearly negative, Q2 is near zero, Q3 is positive but its interval crosses zero,
and Q4 is negative. The figure supports a nuanced conclusion rather than a
binary one.

**04 Is it beautiful?** The single accent colour, generous whitespace and clean
axis labels keep attention on the estimates. The zero line is the only strong
reference mark.

**05 Is it insightful?** The insight is that adjustment changes the crude
pattern: the wet/damp gap is not positive everywhere, and the Q3 estimate is
uncertain. This is why the report pairs the crude figure with the adjusted
figure instead of showing only one.
"""
)

md(
    """
### Figure 4 — Wet/damp × density interaction odds ratios

**01 Effective visual design.** Odds ratios are plotted on a log scale with a
reference line at 1, 95% confidence intervals and ordered quartile labels. A log
scale is the correct scale for ratios; a linear scale would visually exaggerate
ratios above 1.

**02 Is it truthful?** The figure shows the interaction terms relative to Q1,
with intervals. It does not hide the fact that an OR above 1 is a relative
measure and can coexist with a negative absolute risk difference in some
quartiles; that is why Figure 3 is reported alongside it.

**03 Is it functional?** A reader can see whether each quartile's wet/damp OR
differs from the Q1 reference and whether the interval excludes 1. It is a
compact summary of the interaction terms.

**04 Is it beautiful?** The figure is sparse and readable, with consistent
colour and no unnecessary gridlines. The vertical reference line anchors the
interpretation.

**05 Is it insightful?** The interaction is detectable, but the ORs alone do not
tell the whole story: Q2–Q4 are above 1 relative to Q1, while the adjusted risk
differences in Figure 3 are negative in Q1 and Q4. The pair of figures shows why
relative and absolute measures must be read together.
"""
)

md(
    """
## 10. Reading the results

The crude pattern is not monotonic: wet/damp is lower than dry in the lowest
density quartile, higher in Q2–Q3, and close to dry in Q4. After full adjustment
the gaps move toward zero or negative, which is consistent with road-environment
composition (speed, urban/rural, light) explaining part of the crude pattern.
The interaction is statistically detectable, but the direction is not a simple
"wet is worse everywhere" story.

**Data decision.** No additional dataset is required for the stated question.
The DfT file already contains the outcome, exposure and road-environment
covariates; ONS density supplies the effect modifier. Traffic-volume data would
change the question to collision risk per vehicle-kilometre, and NRS Scotland
would add only 4% of collisions with a cross-census boundary join. The code was
improved instead: minimal-adjustment model, LAD-density sensitivity,
weather-defined robustness, risk differences alongside ORs, and a joint Wald
test.

**Guardrails.** These are associations among reported collisions, not causal
effects. Density is not traffic volume. The LSOA 2011→2021 mapping is validated
but approximate. Scotland is excluded from density analysis.
"""
)

notebook = nbf.v4.new_notebook()
notebook["cells"] = cells
notebook["metadata"] = {
    "kernelspec": {
        "display_name": "csp",
        "language": "python",
        "name": "csp",
    },
    "language_info": {"name": "python", "version": "3.13"},
}
OUT.write_text(nbf.writes(notebook), encoding="utf-8")
print(f"Wrote {OUT}")
