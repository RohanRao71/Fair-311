"""Publication figures for the replicated policy study (300 dpi PNG in ``figures/``).

Colour follows the policy family in a fixed categorical order (never its rank); income
quartiles use the ordinal blue ramp; the before/after difference map uses a blue (better) /
red (worse) diverging scale with a neutral grey midpoint. Every figure shows means over
replication units with 95% bootstrap CIs.
"""

from __future__ import annotations

from typing import Any

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm

from common.config import data_path
from common.plotting import CATEGORICAL, EXCLUDED, INK, INK_2, QUARTILE_COLORS, QUARTILE_LABELS, set_style

FAMILY_STYLE: dict[str, tuple[str, str]] = {  # family -> (legend label, colour)
    "fcfs": ("A. FCFS (no optimisation)", CATEGORICAL[0]),
    "efficiency_lp": ("B. Efficiency-only LP", CATEGORICAL[1]),
    "fair_lp_raw": ("C. Fair LP, observed demand", CATEGORICAL[2]),
    "fair_lp_corrected": ("D. Fair LP, corrected demand", CATEGORICAL[3]),
    "maxmin_lp_raw": ("Max-min LP, observed", CATEGORICAL[4]),
    "maxmin_lp_corrected": ("Max-min LP, corrected", CATEGORICAL[5]),
}
SEQ = LinearSegmentedColormap.from_list("seq_blue", ["#eaf3fd", "#84b9f3", "#1b64be", "#0e3d7e"])
DIV = LinearSegmentedColormap.from_list("div_blue_red", ["#1b64be", "#84b9f3", "#efefef", "#f39a9a", "#c8282a"])
DATASET_TITLE = {"real": "Real complaints (8 fixed 4-week windows)",
                 "synthetic": "Semi-synthetic (10 seeds, true incidents known)"}


def _main(summary: pd.DataFrame, dataset: str) -> pd.DataFrame:
    return summary[(summary["study"] == "main") & (summary["dataset"] == dataset)]


def _metric(s: pd.DataFrame, metric: str) -> pd.DataFrame:
    return s[s["metric"] == metric].set_index("policy_key")


def _err(df: pd.DataFrame, scale: float = 1.0) -> np.ndarray:
    return np.vstack([(df["mean"] - df["ci_lo"]) * scale, (df["ci_hi"] - df["mean"]) * scale])


def _save(fig: plt.Figure, name: str) -> None:
    fig.savefig(data_path("figures", name), dpi=300, bbox_inches="tight")
    plt.close(fig)


# --------------------------------------------------------------------------- 1. price of fairness
def price_of_fairness(summary: pd.DataFrame) -> None:
    """Fairness (x: best-worst quartile gap of the primary failure metric) vs cost (y: PoF)."""
    set_style()
    fair_metric = {"real": ("sla_fail_share_gap", "Best-worst quartile gap in SLA failures (pp)"),
                   "synthetic": ("true_unresolved_share_gap",
                                 "Best-worst quartile gap in unresolved true problems (pp)")}
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.8))
    for ax, ds in zip(axes, ("real", "synthetic"), strict=True):
        s = _main(summary, ds)
        x_all, y_all = _metric(s, fair_metric[ds][0]), _metric(s, "pof_mean_wait")
        for fam, (label, color) in FAMILY_STYLE.items():
            keys = [k for k in x_all.index if x_all.loc[k, "family"] == fam]
            if not keys:
                continue
            x, y = x_all.loc[keys], y_all.loc[keys]
            order = np.argsort(x["epsilon"].fillna(-1).to_numpy())
            x, y = x.iloc[order], y.iloc[order]
            line = fam.startswith("fair_lp")
            xs, ys = x["mean"] * 100, y["mean"] * 100
            # CIs drawn faint so overlapping policies stay readable; markers and curves on top
            ax.errorbar(xs, ys, xerr=_err(x, 100), yerr=_err(y, 100), fmt="none", ecolor=color, alpha=0.35,
                        elinewidth=1, capsize=0)
            ax.plot(xs, ys, "-o" if line else ("s" if not fam.startswith("maxmin") else "D"), color=color,
                    ms=7 if line else 8, mec="white", mew=1, label=label, lw=2 if line else 0)
            if fam == "fair_lp_corrected":  # label only the D curve ends to avoid collisions
                for (_, xi), (_, yi) in zip(x.iloc[[0, -1]].iterrows(), y.iloc[[0, -1]].iterrows(), strict=True):
                    ax.annotate(f"ε={xi['epsilon']:g}", (xi["mean"] * 100, yi["mean"] * 100), xytext=(6, 5),
                                textcoords="offset points", fontsize=7.5, color=INK_2)
        ax.axhline(0, color=INK_2, lw=0.7, ls=":")
        ax.set_xlabel(fair_metric[ds][1] + "  ← fairer")
        ax.set_ylabel("Mean wait vs B (%)  (below 0 = shorter waits)")
        ax.set_title(DATASET_TITLE[ds])
        ax.grid(axis="x", visible=True)
    axes[0].legend(fontsize=8, loc="lower left")
    fig.text(0.01, -0.02, "Faint lines: 95% bootstrap CIs over units. Curves join ε = 0, 0.1, 0.25, 0.5 "
             "(labelled ends: D only).", fontsize=7.5, color=INK_2)
    fig.suptitle("Price of fairness: what each policy costs in waiting time for the equity it buys",
                 x=0.01, ha="left", fontweight="bold")
    fig.tight_layout()
    _save(fig, "price_of_fairness.png")


# --------------------------------------------------------------------------- 2. per-quartile bars
def quartile_bars(qsum: pd.DataFrame, eps: float) -> None:
    set_style()
    keys = [("fcfs-raw", "fcfs"), ("efficiency_lp-raw", "efficiency_lp"), (f"fair_lp-raw-e{eps:g}", "fair_lp_raw"),
            (f"fair_lp-corrected-e{eps:g}", "fair_lp_corrected")]
    panels = [("real", "sla_fail_share", "Reports waiting > SLA or never served (%)"),
              ("synthetic", "true_unresolved_share", "True problems never inspected in time (%)")]
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.6))
    width = 0.2
    for ax, (ds, metric, ylabel) in zip(axes, panels, strict=True):
        q = qsum[(qsum["dataset"] == ds) & (qsum["metric"] == metric)]
        for j, (key, fam) in enumerate(keys):
            s = q[q["policy_key"] == key].sort_values("income_quartile")
            if s.empty:
                continue
            label, color = FAMILY_STYLE[fam]
            if fam.startswith("fair"):
                label += f" (ε={eps:g})"
            xs = s["income_quartile"].to_numpy() + (j - 1.5) * width
            ax.bar(xs, s["mean"] * 100, width=width, color=color, edgecolor="white", linewidth=1.5, label=label)
            ax.errorbar(xs, s["mean"] * 100, yerr=_err(s, 100), fmt="none", ecolor=INK, elinewidth=1, capsize=2)
        ax.set_xticks([1, 2, 3, 4], [QUARTILE_LABELS[k] for k in range(1, 5)])
        ax.set_ylabel(ylabel)
        ax.set_title(DATASET_TITLE[ds])
    axes[1].legend(fontsize=8, loc="upper right")
    fig.suptitle("Service failures by income quartile (bars: mean, whiskers: 95% CI)", x=0.01, ha="left",
                 fontweight="bold")
    fig.tight_layout()
    _save(fig, "quartile_failures.png")


# --------------------------------------------------------------------------- 3. before / after map
def nta_map(nmap: pd.DataFrame, eps: float) -> None:
    set_style()
    geo = gpd.read_file(data_path("processed", "nta_boundaries.geojson"))[["nta_code", "geometry"]]
    before, after = "efficiency_lp-raw", f"fair_lp-corrected-e{eps:g}"
    rows = [("real", "sla_fail_share", "SLA failures (%)"), ("synthetic", "true_unresolved_share",
                                                             "True problems unresolved (%)")]
    fig, axes = plt.subplots(2, 3, figsize=(13.5, 9.6))
    for r, (ds, metric, name) in enumerate(rows):
        m = nmap[nmap["dataset"] == ds].pivot_table(index="nta_code", columns="policy_key", values=metric)
        if before not in m or after not in m:
            continue
        g = geo.merge((m[[before, after]] * 100).reset_index(), on="nta_code", how="left")
        g["diff"] = g[after] - g[before]
        vmax = np.nanpercentile(np.r_[g[before], g[after]], 98)
        dmax = np.nanpercentile(np.abs(g["diff"]), 98) or 1.0
        panels = [(before, f"B. Efficiency-only: {name}", SEQ, None),
                  (after, f"D. Fair, corrected (ε={eps:g}): {name}", SEQ, None),
                  ("diff", "Change D − B (pp; blue = better)", DIV, TwoSlopeNorm(0, -dmax, dmax))]
        for c, (col, title, cmap, norm) in enumerate(panels):
            ax = axes[r][c]
            g.plot(ax=ax, color=EXCLUDED, linewidth=0)
            kw: dict[str, Any] = {"norm": norm} if norm else {"vmin": 0, "vmax": vmax}
            g[g[col].notna()].plot(column=col, cmap=cmap, ax=ax, linewidth=0.15, edgecolor="white", legend=True,
                                   legend_kwds={"shrink": 0.6}, **kw)
            ax.set_axis_off()
            ax.set_title(title, fontsize=9.5)
        axes[r][0].text(-0.02, 0.5, DATASET_TITLE[ds], transform=axes[r][0].transAxes, rotation=90, va="center",
                        ha="right", fontsize=10, fontweight="bold", color=INK)
    fig.suptitle("Before / after by neighbourhood (grey: non-residential or no complaints)", x=0.01, ha="left",
                 fontweight="bold")
    fig.tight_layout()
    _save(fig, "nta_map_before_after.png")


# --------------------------------------------------------------------------- 4. time series
def failure_timeseries(series: pd.DataFrame, cfg: dict[str, Any]) -> None:
    set_style()
    keys = list(dict.fromkeys(series["policy_key"]))
    labels = dict(zip(series["policy_key"], series["label"], strict=False))
    fig, axes = plt.subplots(2, len(keys), figsize=(4.4 * len(keys), 7.2), sharex=True, sharey="row")
    for r, ds in enumerate(("real", "synthetic")):
        for c, key in enumerate(keys):
            ax = axes[r][c]
            s = series[(series["dataset"] == ds) & (series["policy_key"] == key)]
            for q in range(1, 5):
                sq = s[s["income_quartile"] == q]
                t = pd.to_datetime(sq["cycle_ts_ms"], unit="ms")
                ax.plot(t, sq["over_sla_reports"], color=QUARTILE_COLORS[q], lw=2, label=QUARTILE_LABELS[q])
            ax.set_title(labels[key] if r == 0 else "", fontsize=9.5)
            if c == 0:
                ax.set_ylabel(f"{ds.capitalize()}: open reports past {cfg['experiments']['sla_hours']} h")
            ax.tick_params(axis="x", rotation=30, labelsize=8)
    axes[0][-1].legend(fontsize=8, loc="upper left")
    d = cfg["experiments"]["demo"]
    fig.suptitle(f"Service failures over one replayed week from {d['start']} (4-hour cycles)", x=0.01, ha="left",
                 fontweight="bold")
    fig.tight_layout()
    _save(fig, "failure_timeseries.png")


# --------------------------------------------------------------------------- 5. ablation
def ablation(summary: pd.DataFrame) -> None:
    """Correction on (D) vs off (C) across epsilon, with B as reference."""
    set_style()
    panels = [("real", "sla_fail_share_worst_q", "Worst-quartile SLA failures (%)"),
              ("synthetic", "true_unresolved_share_worst_q", "Worst-quartile true problems unresolved (%)"),
              ("synthetic", "true_unresolved_share", "All true problems unresolved (%)")]
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.4))
    for ax, (ds, metric, ylabel) in zip(axes, panels, strict=True):
        s = _metric(_main(summary, ds), metric)
        for fam in ("fair_lp_raw", "fair_lp_corrected"):
            f = s[s["family"] == fam].sort_values("epsilon")
            label, color = FAMILY_STYLE[fam]
            ax.plot(f["epsilon"], f["mean"] * 100, "-o", color=color, mec="white", mew=1, label=label)
            ax.fill_between(f["epsilon"], f["ci_lo"] * 100, f["ci_hi"] * 100, color=color, alpha=0.15, lw=0)
        b = s[s["family"] == "efficiency_lp"]
        if not b.empty:
            label, color = FAMILY_STYLE["efficiency_lp"]
            ax.axhline(b["mean"].iloc[0] * 100, color=color, ls="--", lw=1.5, label=label)
            ax.axhspan(b["ci_lo"].iloc[0] * 100, b["ci_hi"].iloc[0] * 100, color=color, alpha=0.08, lw=0)
        ax.set_xlabel("Fairness slack ε (0 = strict)")
        ax.set_ylabel(ylabel)
        ax.set_title("Real" if ds == "real" else "Semi-synthetic")
    axes[0].legend(fontsize=8, loc="best")
    fig.suptitle("Ablation: under-reporting correction on (D) vs off (C); bands = 95% CI", x=0.01, ha="left",
                 fontweight="bold")
    fig.tight_layout()
    _save(fig, "value_of_correction.png")


# --------------------------------------------------------------------------- 6. sensitivity
def sensitivity(summary: pd.DataFrame, cfg: dict[str, Any]) -> None:
    set_style()
    base_k, base_h = int(cfg["dispatch"]["inspectors"]), int(cfg["stream"]["cycle_hours"])
    e = cfg["experiments"]["sensitivity"]["epsilon"]
    s = summary[summary["family"].isin(["efficiency_lp", "fair_lp_raw", "fair_lp_corrected"])]
    s = s[s["epsilon"].isna() | (s["epsilon"] == e)]
    rows = [("real", "sla_fail_share_worst_q", "Worst-quartile SLA failures (%)"),
            ("synthetic", "true_unresolved_share_worst_q", "Worst-quartile unresolved (%)")]
    cols = [("inspectors", "Inspectors (K)", "cycle_hours", base_h), ("cycle_hours", "Cycle length (hours)",
                                                                       "inspectors", base_k)]
    fig, axes = plt.subplots(2, 2, figsize=(11.5, 8))
    for r, (ds, metric, ylabel) in enumerate(rows):
        for c, (xcol, xlabel, fixcol, fixval) in enumerate(cols):
            ax = axes[r][c]
            d = s[(s["dataset"] == ds) & (s["metric"] == metric) & (s[fixcol] == fixval)]
            for fam in ("efficiency_lp", "fair_lp_raw", "fair_lp_corrected"):
                f = d[d["family"] == fam].sort_values(xcol)
                if f.empty:
                    continue
                label, color = FAMILY_STYLE[fam]
                ax.errorbar(f[xcol], f["mean"] * 100, yerr=_err(f, 100), fmt="-o", color=color, mec="white",
                            mew=1, elinewidth=1, label=label + (f" ε={e:g}" if fam.startswith("fair") else ""))
            ax.set_xlabel(xlabel)
            ax.set_ylabel(f"{ds.capitalize()}: {ylabel}")
            ax.set_xticks(sorted(d[xcol].unique()))
    axes[0][0].legend(fontsize=8)
    fig.suptitle(f"Sensitivity to capacity (cycle fixed at {base_h} h) and cycle length (K fixed at {base_k})",
                 x=0.01, ha="left", fontweight="bold")
    fig.tight_layout()
    _save(fig, "sensitivity.png")


def draw_all(res: dict[str, pd.DataFrame], quarts: pd.DataFrame, nmap: pd.DataFrame, series: pd.DataFrame,
             cfg: dict[str, Any]) -> None:
    del quarts  # per-quartile CIs come from res["quartile_summary"]
    eps = cfg["experiments"]["highlight_epsilon"]
    price_of_fairness(res["summary"])
    quartile_bars(res["quartile_summary"], eps)
    nta_map(nmap, eps)
    failure_timeseries(series, cfg)
    ablation(res["summary"])
    if (res["summary"]["study"] == "sensitivity").any():
        sensitivity(res["summary"], cfg)
