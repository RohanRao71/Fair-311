"""Shared publication-style matplotlib settings.

Income quartiles are ordinal, so they use one validated blue ramp, light (Q1, lowest
income) -> dark (Q4). Policies are categorical and use the fixed categorical order.
"""

from __future__ import annotations

import matplotlib as mpl
import matplotlib.pyplot as plt

QUARTILE_COLORS: dict[int, str] = {1: "#84b9f3", 2: "#338ced", 3: "#1b64be", 4: "#0e3d7e"}
QUARTILE_LABELS: dict[int, str] = {1: "Q1 (lowest income)", 2: "Q2", 3: "Q3", 4: "Q4 (highest income)"}
CATEGORICAL = ["#257de0", "#f47230", "#00b894", "#f2a600", "#c74bd6", "#0aac23", "#e0457b", "#7a62e0"]
INK, INK_2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
EXCLUDED = "#e7e7e7"


def set_style() -> None:
    mpl.rcParams.update({
        "figure.dpi": 110,
        "savefig.dpi": 300,
        "savefig.bbox": "tight",
        "font.size": 10,
        "axes.titlesize": 11,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "axes.labelcolor": INK_2,
        "axes.edgecolor": AXIS,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "axes.grid.axis": "y",
        "axes.axisbelow": True,
        "grid.color": GRID,
        "grid.linewidth": 0.6,
        "xtick.color": INK_2,
        "ytick.color": INK_2,
        "text.color": INK,
        "legend.frameon": False,
        "lines.linewidth": 2,
        "lines.markersize": 6,
    })


def quartile_bar(ax: plt.Axes, values: dict[int, float], fmt: str = "{:,.0f}") -> None:
    """Bar per quartile with a direct value label on each bar (4 bars -> all labelled)."""
    qs = sorted(values)
    bars = ax.bar([f"Q{q}" for q in qs], [values[q] for q in qs],
                  color=[QUARTILE_COLORS[q] for q in qs], width=0.62, edgecolor="white", linewidth=2)
    for b, q in zip(bars, qs, strict=True):
        ax.annotate(fmt.format(values[q]), (b.get_x() + b.get_width() / 2, b.get_height()),
                    xytext=(0, 3), textcoords="offset points", ha="center", va="bottom",
                    fontsize=9, color=INK)
    ax.set_xlabel("Income quartile (Q1 = lowest)")
