"""Logistic regression, adjusted risk differences and model diagnostics."""

from __future__ import annotations

from math import sqrt

import numpy as np
import pandas as pd
import patsy
import statsmodels.formula.api as smf
from scipy.special import expit

from . import config


def fit_logit(
    df: pd.DataFrame,
    formula: str,
    cluster_col: str = "police_force",
) -> object:
    """Fit a logistic model with cluster-robust standard errors by police force."""
    if cluster_col not in df.columns:
        raise KeyError(f"Missing cluster column: {cluster_col}")
    model = smf.logit(formula, data=df)
    result = model.fit(
        disp=0,
        maxiter=200,
        cov_type="cluster",
        cov_kwds={"groups": df[cluster_col]},
    )
    if not result.mle_retvals.get("converged", False):
        raise RuntimeError("Logistic model did not converge")
    # smf.logit does not retain patsy's DesignInfo on the result, so build it
    # once from the fitting data and attach it for later counterfactual matrices.
    result._design_info = patsy.dmatrix(
        formula.split("~", 1)[1], df, return_type="dataframe"
    ).design_info
    return result


def model_diagnostics(result) -> dict[str, float]:
    """Return a small, readable set of model diagnostics."""
    return {
        "n": int(result.nobs),
        "df_model": int(result.df_model),
        "pseudo_r2": float(result.prsquared),
        "log_likelihood": float(result.llf),
        "aic": float(result.aic),
        "converged": bool(result.mle_retvals.get("converged", False)),
        "condition_number": float(np.linalg.cond(result.model.exog)),
    }


def tidy_coefficients(result) -> pd.DataFrame:
    """Convert a fitted model to an OR/CI/p table."""
    params = result.params
    conf = result.conf_int()
    out = pd.DataFrame(
        {
            "term": params.index,
            "coef": params.to_numpy(dtype=float),
            "or": np.exp(params.to_numpy(dtype=float)),
            "or_ci_lo": np.exp(conf.iloc[:, 0].to_numpy(dtype=float)),
            "or_ci_hi": np.exp(conf.iloc[:, 1].to_numpy(dtype=float)),
            "p_value": result.pvalues.to_numpy(dtype=float),
        }
    )
    return out


def _design_matrix(result, data: pd.DataFrame) -> pd.DataFrame:
    """Build a design matrix using the fitted model's design information."""
    design_info = getattr(result, "_design_info", None)
    if design_info is None:
        raise AttributeError("Fitted model has no stored design information")
    matrix = patsy.build_design_matrices(
        [design_info], data, return_type="dataframe"
    )[0]
    return matrix


def _beta_and_cov(result, columns: pd.Index):
    beta = result.params.reindex(columns).to_numpy(dtype=float)
    cov = (
        result.cov_params()
        .reindex(index=columns, columns=columns)
        .to_numpy(dtype=float)
    )
    return beta, cov


def _risk_with_ci(
    result,
    data: pd.DataFrame,
) -> tuple[float, float, float]:
    """Mean predicted risk and delta-method 95% CI, in percent."""
    matrix = _design_matrix(result, data)
    beta, cov = _beta_and_cov(result, matrix.columns)
    x = np.asarray(matrix, dtype=float)
    p = expit(x @ beta)
    gradient = ((p * (1 - p))[:, None] * x).mean(axis=0)
    se = sqrt(float(gradient @ cov @ gradient))
    risk = float(p.mean())
    return 100 * risk, 100 * (risk - 1.96 * se), 100 * (risk + 1.96 * se)


def adjusted_risk_difference(
    result,
    data: pd.DataFrame,
    exposure_col: str,
    exposed,
    reference,
    group_col: str | None = "density_q",
) -> pd.DataFrame:
    """Adjusted risk difference (exposed - reference) by group.

    This is a g-computation on the observed rows in each group: all other
    covariates stay at their observed values, only the exposure is changed.
    Confidence intervals use the delta method with the fitted cluster-robust
    covariance matrix.
    """
    groups = config.DENSITY_ORDER if group_col else ["All"]
    rows: list[dict] = []
    for group in groups:
        cell = data.copy() if group_col is None else data[data[group_col] == group].copy()
        if len(cell) == 0:
            continue

        cell_exposed = cell.copy()
        cell_reference = cell.copy()
        cell_exposed[exposure_col] = exposed
        cell_reference[exposure_col] = reference

        x_exposed = _design_matrix(result, cell_exposed)
        x_reference = _design_matrix(result, cell_reference)
        beta, cov = _beta_and_cov(result, x_exposed.columns)

        x1 = np.asarray(x_exposed, dtype=float)
        x0 = np.asarray(x_reference, dtype=float)
        p1 = expit(x1 @ beta)
        p0 = expit(x0 @ beta)
        diff = p1 - p0

        gradient = (
            (p1 * (1 - p1))[:, None] * x1 - (p0 * (1 - p0))[:, None] * x0
        ).mean(axis=0)
        se = sqrt(float(gradient @ cov @ gradient))
        risk1, risk1_lo, risk1_hi = _risk_with_ci(result, cell_exposed)
        risk0, risk0_lo, risk0_hi = _risk_with_ci(result, cell_reference)

        rows.append(
            {
                "group": group,
                "n": len(cell),
                "risk_exposed_pct": risk1,
                "risk_exposed_ci_lo": risk1_lo,
                "risk_exposed_ci_hi": risk1_hi,
                "risk_reference_pct": risk0,
                "risk_reference_ci_lo": risk0_lo,
                "risk_reference_ci_hi": risk0_hi,
                "risk_difference_pp": 100 * float(diff.mean()),
                "risk_difference_ci_lo": 100 * (float(diff.mean()) - 1.96 * se),
                "risk_difference_ci_hi": 100 * (float(diff.mean()) + 1.96 * se),
            }
        )
    return pd.DataFrame(rows)


def interaction_wald(result, exposure_token: str) -> dict[str, float]:
    """Joint Wald test for the interaction terms containing exposure_token."""
    names = [
        term
        for term in result.params.index
        if exposure_token in term and "density_q" in term
    ]
    if not names:
        return {"chi2": float("nan"), "p_value": float("nan"), "df": 0}
    r = np.zeros((len(names), len(result.params)))
    for row, name in enumerate(names):
        r[row, result.params.index.get_loc(name)] = 1.0
    test = result.wald_test(r, scalar=True)
    return {"chi2": float(test.statistic), "p_value": float(test.pvalue), "df": len(names)}


def interaction_table(result, exposure_token: str) -> pd.DataFrame:
    """Extract the interaction ORs for a compact robustness table."""
    table = tidy_coefficients(result)
    mask = table["term"].str.contains(exposure_token, regex=False) & table[
        "term"
    ].str.contains("density_q", regex=False)
    out = table.loc[mask].copy()
    out["term"] = (
        out["term"]
        .str.replace(r"C\(surface, Treatment\(reference='dry'\)\)", "surface", regex=True)
        .str.replace(r"C\(density_q, Treatment\(reference='Q1 lowest'\)\)", "density", regex=True)
    )
    return out
