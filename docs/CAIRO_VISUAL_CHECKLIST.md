# Cairo Visual Checklist — CISC7204 Team 05

The detailed markdown explanations are in `notebooks/01_team05_analysis.ipynb`
(Section 9). This file is a compact checklist for the report and PPT.

Reference: Alberto Cairo, *The Truthful Art* / *The Functional Art* — five tests:
truthful, functional, beautiful, insightful, and guided by effective visual-design principles.

---

## Figure 1 — Crude KSI share by recorded road-surface condition

| Question | Answer |
|---|---|
| **01 Effective design** | Zero baseline, ordered y-axis, direct labels, counts, 95% Wilson intervals, no 3D/chartjunk; labels work without colour. |
| **02 Truthful?** | Shows all five categories, denominators and uncertainty; no causal claim; overlapping intervals are not presented as a clear ranking. |
| **03 Functional?** | Lets the reader compare KSI shares directly and see that wet/damp and flood are higher, snow/frost lower. |
| **04 Beautiful?** | Restrained palette, consistent typography, annotations above intervals, generous whitespace. |
| **05 Insightful?** | Differences are modest and flood has a small n; the figure motivates adjustment and uncertainty reporting, not a “wet roads are dangerous” headline. |

---

## Figure 2 — Crude KSI share by surface and density quartile

| Question | Answer |
|---|---|
| **01 Effective design** | Two series, common y-axis, 95% intervals, ordered quartiles, direct legend, zero baseline. |
| **02 Truthful?** | Explicitly crude; E&W only; dry vs wet/damp; area-level quartiles; intervals shown; no adjustment. |
| **03 Functional?** | Makes the non-monotonic pattern visible: negative Q1, positive Q2–Q3, near zero Q4. |
| **04 Beautiful?** | Consistent two-colour palette, light grid, readable labels, no chartjunk. |
| **05 Insightful?** | The gap changes sign across quartiles; this is why the question asks whether the gap *varies*, not whether it is uniformly larger. |

---

## Figure 3 — Adjusted wet/damp minus dry KSI risk difference

| Question | Answer |
|---|---|
| **01 Effective design** | Dot-and-interval plot with zero line; y-axis in percentage points; one point per quartile. |
| **02 Truthful?** | Model-adjusted, cluster-robust, 95% CI; zero line; no causal claim; states conditional road-environment interpretation. |
| **03 Functional?** | Shows magnitude and uncertainty: Q1 negative, Q2 near zero, Q3 positive but CI crosses zero, Q4 negative. |
| **04 Beautiful?** | Single accent colour, clean axes, zero line as the only strong reference. |
| **05 Insightful?** | Adjustment changes the crude pattern; the wet/damp gap is not positive everywhere. Pair with Figure 2, not a standalone “effect” plot. |

---

## Figure 4 — Wet/damp × density interaction odds ratios

| Question | Answer |
|---|---|
| **01 Effective design** | Log scale for ORs, reference line at 1, 95% CIs, ordered quartiles. |
| **02 Truthful?** | ORs with intervals; reference Q1; log scale appropriate; notes that ORs are relative and can coexist with negative absolute risk differences. |
| **03 Functional?** | Shows whether each quartile differs from the Q1 reference and whether the interval excludes 1. |
| **04 Beautiful?** | Sparse, readable, consistent colour, minimal grid. |
| **05 Insightful?** | Interaction is detectable, but ORs alone do not tell the absolute story; read with Figure 3. |

---

## Common caveats for all four figures

- These are associations among reported collisions, not causal effects.
- Density is not traffic volume.
- Scotland is excluded from density analysis.
- The LSOA 2011→2021 mapping is validated but approximate.
- The full model adjusts for speed/light/urban/rural, which may be downstream of
  weather/surface; it is a conditional association, not a total effect.
- ORs and risk differences answer different questions; report both.
