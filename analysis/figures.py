"""Publication-style figures for the analysis outputs."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from . import config


def _style() -> None:
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 9,
            "axes.titlesize": 10,
            "axes.labelsize": 9,
            "xtick.labelsize": 8,
            "ytick.labelsize": 8,
            "legend.fontsize": 8,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "grid.alpha": 0.25,
            "grid.linewidth": 0.6,
            "figure.dpi": 150,
            "savefig.dpi": 300,
        }
    )


def plot_surface_ksi(table: pd.DataFrame, path: Path) -> None:
    """Figure 1: crude KSI share by surface, with 95% Wilson intervals."""
    _style()
    table = table.set_index("surface").loc[config.SURFACE_ORDER].reset_index()
    x = np.arange(len(table))
    colors = [config.SURFACE_COLORS[s] for s in table["surface"]]
    fig, ax = plt.subplots(figsize=(7.0, 3.6))
    ax.bar(x, table["ksi_pct"], color=colors, width=0.65, alpha=0.9)
    ax.errorbar(
        x,
        table["ksi_pct"],
        yerr=[
            table["ksi_pct"] - table["ksi_ci_lo"],
            table["ksi_ci_hi"] - table["ksi_pct"],
        ],
        fmt="none",
        ecolor="#222222",
        capsize=3,
        linewidth=1,
    )
    ax.set_xticks(x)
    ax.set_xticklabels([config.SURFACE_LABELS[s] for s in table["surface"]])
    ax.set_ylabel("KSI share of collisions (%)")
    ax.set_title("Crude KSI share by recorded road-surface condition, Great Britain 2021–2025", loc="left")
    for xi, row in zip(x, table.itertuples()):
        ax.text(
            xi,
            row.ksi_ci_hi + 1.0,
            f"{row.ksi_pct:.1f}%\n(n={row.n:,})",
            ha="center",
            va="bottom",
            fontsize=7,
        )
    ax.set_ylim(0, max(table["ksi_ci_hi"]) + 9)
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)


def plot_surface_by_density(table: pd.DataFrame, path: Path) -> None:
    """Figure 2: crude KSI share for dry vs wet/damp across density quartiles."""
    _style()
    table = table.set_index("density_q").loc[config.DENSITY_ORDER].reset_index()
    x = np.arange(len(table))
    fig, ax = plt.subplots(figsize=(7.0, 3.8))
    for surface, color, label in [
        ("dry", config.SURFACE_COLORS["dry"], "Dry surface"),
        ("wet", config.SURFACE_COLORS["wet_damp"], "Wet/damp surface"),
    ]:
        values = table[f"ksi_{surface}_pct"]
        low = table[f"ksi_{surface}_ci_lo"]
        high = table[f"ksi_{surface}_ci_hi"]
        ax.errorbar(
            x,
            values,
            yerr=[values - low, high - values],
            fmt="o-",
            color=color,
            label=label,
            capsize=3,
            linewidth=1.6,
            markersize=5,
        )
    ax.set_xticks(x)
    ax.set_xticklabels([config.DENSITY_LABELS[q] for q in table["density_q"]])
    ax.set_xlabel("Population-density quartile (LSOA, England and Wales)")
    ax.set_ylabel("KSI share of collisions (%)")
    ax.set_title("Crude KSI share by surface and density quartile (dry vs wet/damp)", loc="left")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)


def plot_adjusted_risk(table: pd.DataFrame, path: Path) -> None:
    """Figure 3: adjusted risk difference (wet/damp - dry) by density quartile."""
    _style()
    table = table.set_index("group").loc[config.DENSITY_ORDER].reset_index()
    x = np.arange(len(table))
    fig, ax = plt.subplots(figsize=(7.0, 3.6))
    ax.axhline(0, color="#333333", linewidth=1)
    ax.errorbar(
        x,
        table["risk_difference_pp"],
        yerr=[
            table["risk_difference_pp"] - table["risk_difference_ci_lo"],
            table["risk_difference_ci_hi"] - table["risk_difference_pp"],
        ],
        fmt="o",
        color="#C26A3A",
        ecolor="#333333",
        capsize=4,
        markersize=6,
        linewidth=1.5,
    )
    ax.set_xticks(x)
    ax.set_xticklabels([config.DENSITY_LABELS[q] for q in table["group"]])
    ax.set_xlabel("Population-density quartile (LSOA, England and Wales)")
    ax.set_ylabel("Adjusted risk difference (pp)")
    ax.set_title("Adjusted wet/damp minus dry KSI risk difference", loc="left")
    ax.grid(axis="y")
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)


def plot_interaction_forest(table: pd.DataFrame, path: Path) -> None:
    """Figure 4: ORs for wet/damp x density interaction terms."""
    _style()
    if table.empty:
        return
    table = table.copy()
    table["label"] = (
        table["term"]
        .str.extract(r"\[T\.(Q[1-4][^\]]*)\]", expand=False)
        .fillna(table["term"])
    )
    y = np.arange(len(table))
    fig, ax = plt.subplots(figsize=(6.6, 3.6))
    ax.axvline(1, color="#333333", linewidth=1)
    ax.errorbar(
        table["or"],
        y,
        xerr=[table["or"] - table["or_ci_lo"], table["or_ci_hi"] - table["or"]],
        fmt="o",
        color="#2E5E8C",
        ecolor="#333333",
        capsize=3,
        markersize=5,
    )
    ax.set_yticks(y)
    ax.set_yticklabels(table["label"])
    ax.set_xscale("log")
    ax.set_xlabel("Odds ratio vs dry surface / Q1 (log scale)")
    ax.set_title("Wet/damp × density interaction", loc="left")
    ax.invert_yaxis()
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
