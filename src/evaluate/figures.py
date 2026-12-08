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
    "efficiency_lp_corrected": ("E. Efficiency LP, corrected demand", CATEGORICAL[6]),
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
        for fam, ls in (("efficiency_lp", "--"), ("efficiency_lp_corrected", "-.")):
            b = s[s["family"] == fam]
            if b.empty:
                continue
            label, color = FAMILY_STYLE[fam]
            ax.axhline(b["mean"].iloc[0] * 100, color=color, ls=ls, lw=1.5, label=label)
            ax.axhspan(b["ci_lo"].iloc[0] * 100, b["ci_hi"].iloc[0] * 100, color=color, alpha=0.08, lw=0)
        ax.set_xlabel("Fairness slack ε (0 = strict)")
        ax.set_ylabel(ylabel)
        ax.set_title("Real" if ds == "real" else "Semi-synthetic")
    axes[0].legend(fontsize=8, loc="best")
    fig.suptitle("Ablation: correction on (D) vs off (C), and correction without fairness (E); bands = 95% CI",
                 x=0.01, ha="left",
                 fontweight="bold")
    fig.tight_layout()
    _save(fig, "value_of_correction.png")


# --------------------------------------------------------------------------- 6. sensitivity
def sensitivity(summary: pd.DataFrame, cfg: dict[str, Any]) -> None:
    set_style()
    base_k, base_h = int(cfg["dispatch"]["inspectors"]), int(cfg["stream"]["cycle_hours"])
    e = cfg["experiments"]["sensitivity"]["epsilon"]
    fams = ["efficiency_lp", "fair_lp_raw", "fair_lp_corrected", "efficiency_lp_corrected"]
    s = summary[summary["family"].isin(fams) & summary["study"].isin(["main", "sensitivity"])]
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
            for fam in ("efficiency_lp", "fair_lp_raw", "fair_lp_corrected", "efficiency_lp_corrected"):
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


# --------------------------------------------------------------------------- 7. robustness
def robustness(tests: pd.DataFrame, cfg: dict[str, Any]) -> None:
    """Paired difference vs B in worst-quartile true problems unresolved, per robustness variant."""
    t = tests[(tests["study"] == "robustness") & (tests["metric"] == "true_unresolved_share_worst_q")]
    if t.empty:
        return
    set_style()
    rob = cfg["experiments"]["robustness"]
    base_p = cfg["synthetic"]["report_prob_by_quartile"]
    grad = {f"gradient:{k}": v for k, v in rob["gradients"].items()} | {"default": base_p}
    grad_order = sorted(grad, key=lambda v: grad[v][0] - grad[v][-1], reverse=True)  # reversed ... strong
    grad_names = [f"{v.split(':')[-1] if v != 'default' else 'main'}\nQ1 {grad[v][0]:.2f} → Q4 {grad[v][-1]:.2f}"
                  for v in grad_order]
    grad_order += [f"scenario:{sc}" for sc in rob["scenarios"]]
    grad_names += [f"{sc}\n(misspecified)" for sc in rob["scenarios"]]
    hits = sorted([*rob["hit_rates"], cfg["dispatch"]["proactive_hit_rate"]])
    hit_order = ["default" if h == cfg["dispatch"]["proactive_hit_rate"] else f"hit:{h:g}" for h in hits]
    panels = [(grad_order, grad_names, "Reporting gradient and process"),
              (hit_order, [f"{h:g}" for h in hits], "Proactive hit rate η")]
    fams = [("fair_lp_raw", f"fair_lp-raw-e{rob['epsilon']:g}"), ("fair_lp_corrected",
             f"fair_lp-corrected-e{rob['epsilon']:g}"), ("efficiency_lp_corrected", "efficiency_lp-corrected")]
    fig, axes = plt.subplots(1, 2, figsize=(14, 4.8), gridspec_kw={"width_ratios": [1.6, 1]})
    for ax, (order, names, title) in zip(axes, panels, strict=True):
        xs = np.arange(len(order))
        for j, (fam, key) in enumerate(fams):
            d = t[t["policy_key"] == key].set_index("variant").reindex(order)
            label, color = FAMILY_STYLE[fam]
            off = (j - 1) * 0.22
            ax.bar(xs + off, d["diff_mean"] * 100, width=0.22, color=color, edgecolor="white", label=label)
            err = np.vstack([(d["diff_mean"] - d["diff_ci_lo"]) * 100, (d["diff_ci_hi"] - d["diff_mean"]) * 100])
            ax.errorbar(xs + off, d["diff_mean"] * 100, yerr=err, fmt="none", ecolor=INK, elinewidth=1, capsize=2)
        ax.axhline(0, color=INK_2, lw=0.8)
        ax.set_xticks(xs, names, fontsize=8)
        ax.set_title(title)
        ax.set_ylabel("Worst-quartile true problems unresolved,\ndifference vs B (pp; below 0 = better)")
    axes[1].legend(*axes[0].get_legend_handles_labels(), fontsize=8, loc="lower left")
    fig.suptitle(f"Robustness (semi-synthetic, {rob['synthetic_seeds']} seeds; whiskers: 95% CI of the paired "
                 "difference)", x=0.01, ha="left", fontweight="bold")
    fig.tight_layout()
    _save(fig, "robustness.png")


# --------------------------------------------------------------------------- 8. feedback loop
def feedback_loop(fsum: pd.DataFrame, cfg: dict[str, Any]) -> None:
    """Reporting and outcomes over consecutive seasons when reporting responds to service."""
    set_style()
    fb = cfg["experiments"]["feedback"]
    panels = [("p_report_true", 1, "Q1 (lowest income): true P(problem reported)"),
              ("p_report_true", 4, "Q4 (highest income): true P(problem reported)"),
              ("true_unresolved_share_worst_q", 0, "Worst-quartile true problems unresolved (%)"),
              ("true_unresolved_share_gap", 0, "Best-worst gap in unresolved true problems (pp)")]
    fig, axes = plt.subplots(1, 4, figsize=(17, 4.3))
    for ax, (metric, q, title) in zip(axes, panels, strict=True):
        scale = 1 if metric == "p_report_true" else 100
        d = fsum[(fsum["metric"] == metric) & (fsum["income_quartile"] == q)]
        for fam, (label, color) in FAMILY_STYLE.items():
            f = d[d["family"] == fam].sort_values("season")
            if f.empty:
                continue
            ax.plot(f["season"] + 1, f["mean"] * scale, "-o", color=color, mec="white", mew=1, label=label)
            ax.fill_between(f["season"] + 1, f["ci_lo"] * scale, f["ci_hi"] * scale, color=color, alpha=0.15, lw=0)
        ax.set_xlabel("Season")
        ax.set_title(title, fontsize=9.5)
        ax.set_xticks(sorted(d["season"].unique() + 1))
    axes[0].legend(fontsize=7.5, loc="best")
    fig.suptitle(f"Feedback loop: reporting falls where reports wait past the SLA (β = {fb['beta']:g}, tolerated "
                 f"failure share {fb['tolerance']:g}); {fb['seeds']} seeds, bands = 95% CI. "
                 "B is hidden under E in the first two panels: both serve reported complaints identically",
                 x=0.01, ha="left", fontweight="bold")
    fig.tight_layout()
    _save(fig, "feedback_loop.png")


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
    robustness(res["paired_tests"], cfg)
