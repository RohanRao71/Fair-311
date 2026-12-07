"""Replay one heating season under each dispatch policy and compare them.

Policies: FCFS, efficiency-only LP, fair LP on raw demand and on corrected demand for every
epsilon in ``experiments.epsilons``, plus the max-min LP (raw and corrected). Each policy is run
on the real season and on a semi-synthetic season where true incidents are known.

    uv run python -m evaluate.run_experiments [--backend inprocess|kafka] [--datasets real synthetic]

Outputs under ``reports/experiments/``: ``quartile_metrics.csv``, ``run_metrics.csv`` and the
figures ``price_of_fairness.png`` and ``value_of_correction.png`` (in reports/figures).
"""

from __future__ import annotations

import argparse
import logging
import sys
import time
from dataclasses import dataclass
from typing import Any

import matplotlib.pyplot as plt
import pandas as pd

from common.config import data_path, load_config
from common.plotting import CATEGORICAL, INK_2, set_style
from evaluate import datasets
from evaluate.datasets import RunData
from evaluate.metrics import compute
from evaluate.simulator import SimLog, simulate
from optimize.dispatch_lp import DispatchParams, dispatch

log = logging.getLogger(__name__)


@dataclass(frozen=True)
class PolicySpec:
    policy: str
    demand: str
    epsilon: float | None

    @property
    def label(self) -> str:
        names = {"fcfs": "FCFS", "efficiency_lp": "Efficiency LP", "fair_lp": "Fair LP", "maxmin_lp": "Max-min LP"}
        s = names[self.policy]
        if self.policy in ("fair_lp", "maxmin_lp"):
            s += f" ({self.demand})"
        if self.epsilon is not None:
            s += f" ε={self.epsilon:g}"
        return s

    @property
    def family(self) -> str:
        return self.policy if self.policy in ("fcfs", "efficiency_lp") else f"{self.policy}_{self.demand}"

    def run_id(self, dataset: str) -> str:
        eps = "" if self.epsilon is None else f"-e{self.epsilon:g}"
        return f"{dataset}-{self.policy}-{self.demand}{eps}".replace(".", "p")


FAMILY_STYLE = {  # fixed categorical order: colour follows the policy, never its rank
    "fcfs": ("FCFS", CATEGORICAL[0]),
    "efficiency_lp": ("Efficiency LP", CATEGORICAL[1]),
    "fair_lp_raw": ("Fair LP, raw demand", CATEGORICAL[2]),
    "fair_lp_corrected": ("Fair LP, corrected demand", CATEGORICAL[3]),
    "maxmin_lp_raw": ("Max-min LP, raw", CATEGORICAL[4]),
    "maxmin_lp_corrected": ("Max-min LP, corrected", CATEGORICAL[5]),
}


def policy_grid(epsilons: list[float]) -> list[PolicySpec]:
    specs = [PolicySpec("fcfs", "raw", None), PolicySpec("efficiency_lp", "raw", None)]
    for demand in ("raw", "corrected"):
        specs += [PolicySpec("fair_lp", demand, e) for e in epsilons]
        specs.append(PolicySpec("maxmin_lp", demand, None))
    return specs


def run_one(run: RunData, spec: PolicySpec, backend: str, cfg: dict[str, Any]) -> SimLog:
    params = DispatchParams.from_config(cfg, policy=spec.policy, demand_source=spec.demand, epsilon=spec.epsilon)
    p_report = run.p_report if spec.demand == "corrected" else None
    run_id = spec.run_id(run.name)
    if backend == "kafka":
        from evaluate.kafka_runner import run_policy  # needs a broker
        return run_policy(run, params, run_id)
    cycle_ms = cfg["stream"]["cycle_hours"] * 3_600_000
    return simulate(run.events(), lambda req: dispatch(req, params, p_report), run_id, cycle_ms, run.equity_map)


def run_all(backend: str, dataset_names: list[str]) -> tuple[pd.DataFrame, pd.DataFrame]:
    cfg = load_config()
    d = cfg["dispatch"]
    capacity = int(d["inspectors"]) * int(d["capacity_per_inspector"])
    q_rows, r_rows = [], []
    for name in dataset_names:
        run = datasets.real(cfg) if name == "real" else datasets.synthetic(cfg)
        log.info("dataset %s: %d reports", name, len(run.reports))
        for spec in policy_grid(cfg["experiments"]["epsilons"]):
            t0 = time.time()
            sim_log = run_one(run, spec, backend, cfg)
            per_q, row = compute(run, sim_log, capacity, d["proactive_hit_rate"], seed=cfg["synthetic"]["seed"])
            meta = {"dataset": name, "label": spec.label, "family": spec.family, "policy": spec.policy,
                    "demand": spec.demand, "epsilon": spec.epsilon, "backend": backend}
            q_rows.append(per_q.assign(**meta))
            r_rows.append({**meta, **row, "runtime_s": time.time() - t0})
            log.info("%-10s %-32s mean wait %.1fh ratio %.2f util %.2f (%.0fs)", name, spec.label,
                     row["mean_wait_h"], row["wait_ratio_worst_best"], row["utilisation"], time.time() - t0)
    return pd.concat(q_rows, ignore_index=True), pd.DataFrame(r_rows)


# --------------------------------------------------------------------------- figures
def plot_price_of_fairness(runs: pd.DataFrame, path: str) -> None:
    """Mean wait (efficiency) vs worst/best quartile wait ratio (fairness), per dataset."""
    set_style()
    names = list(dict.fromkeys(runs["dataset"]))
    fig, axes = plt.subplots(1, len(names), figsize=(6.2 * len(names), 4.4), squeeze=False)
    for ax, name in zip(axes[0], names, strict=True):
        sub = runs[runs["dataset"] == name]
        for fam, (label, color) in FAMILY_STYLE.items():
            f = sub[sub["family"] == fam].sort_values("epsilon")
            if f.empty:
                continue
            x, y = f["wait_ratio_worst_best"], f["mean_wait_h"]
            if fam.startswith("fair_lp"):
                ax.plot(x, y, "-o", color=color, label=label, mec="white", mew=1, ms=7)
                ends = f.iloc[[0, -1]]  # label only the curve's ends to avoid overlaps
                pts = zip(ends["wait_ratio_worst_best"], ends["mean_wait_h"], ends["epsilon"], strict=True)
                for xi, yi, e in pts:
                    ax.annotate(f"ε={e:g}", (xi, yi), xytext=(5, 4), textcoords="offset points", fontsize=7,
                                color=INK_2)
            else:
                ax.plot(x, y, "D" if fam.startswith("maxmin") else "s", color=color, label=label, ms=8,
                        mec="white", mew=1, ls="none")
        ax.axvline(1.0, color=INK_2, lw=0.6, ls=":")
        ax.set_xlabel("Worst / best quartile mean wait of reported complaints (1 = equal)")
        ax.set_ylabel("Mean wait per report (hours)")
        ax.set_title(f"{name.capitalize()} data")
        ax.grid(axis="x", visible=True)
    axes[0][0].legend(fontsize=8, loc="best")
    fig.suptitle("Price of fairness: efficiency vs equity of waiting time", x=0.01, ha="left", fontweight="bold")
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def plot_value_of_correction(quart: pd.DataFrame, runs: pd.DataFrame, eps: float, path: str) -> None:
    """Semi-synthetic: true incidents left unresolved, by quartile and vs epsilon."""
    set_style()
    q = quart[quart["dataset"] == "synthetic"]
    r = runs[runs["dataset"] == "synthetic"]
    if q.empty:
        return
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.4), gridspec_kw={"width_ratios": [1.25, 1]})
    series = [("fcfs", None), ("efficiency_lp", None), ("fair_lp_raw", eps), ("fair_lp_corrected", eps)]
    width = 0.2
    for j, (fam, e) in enumerate(series):
        s = q[(q["family"] == fam) & ((q["epsilon"] == e) if e is not None else q["epsilon"].isna())]
        s = s.sort_values("income_quartile")
        label, color = FAMILY_STYLE[fam]
        label += f" (ε={e:g})" if e is not None else ""
        xs = s["income_quartile"].to_numpy() + (j - 1.5) * width
        ax1.bar(xs, s["true_unresolved_share"] * 100, width=width, color=color, label=label,
                edgecolor="white", linewidth=1.5)
    ax1.set_xticks([1, 2, 3, 4], ["Q1", "Q2", "Q3", "Q4"])
    ax1.set_xlabel("Income quartile (Q1 = lowest)")
    ax1.set_ylabel("True incidents never inspected in time (%)")
    ax1.set_title("Unresolved true problems by quartile")
    ax1.legend(fontsize=8, loc="upper right")

    for fam in ("fair_lp_raw", "fair_lp_corrected"):
        f = r[r["family"] == fam].sort_values("epsilon")
        label, color = FAMILY_STYLE[fam]
        ax2.plot(f["epsilon"], f["true_unresolved_share_worst_q"] * 100, "-o", color=color, mec="white", mew=1,
                 label=f"{label}: worst quartile")
        ax2.plot(f["epsilon"], f["true_unresolved_share"] * 100, "--", color=color, lw=1.5,
                 label=f"{label}: all")
    for fam, ls in (("fcfs", ":"), ("efficiency_lp", "-.")):
        v = r.loc[r["family"] == fam, "true_unresolved_share_worst_q"]
        if not v.empty:
            label, color = FAMILY_STYLE[fam]
            ax2.axhline(v.iloc[0] * 100, color=color, ls=ls, lw=1.2, label=f"{label}: worst quartile")
    ax2.set_xlabel("Fairness slack ε")
    ax2.set_ylabel("True incidents never inspected in time (%)")
    ax2.set_title("Value of under-reporting correction")
    ax2.legend(fontsize=7.5, loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=2)
    fig.suptitle("Semi-synthetic season: dispatching on corrected demand", x=0.01, ha="left", fontweight="bold")
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def main() -> None:
    for stream in (sys.stdout, sys.stderr):  # labels contain ε; Windows consoles default to cp1252
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    logging.getLogger("estimate.underreporting").setLevel(logging.ERROR)
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--backend", choices=["inprocess", "kafka"], default="inprocess")
    ap.add_argument("--datasets", nargs="+", default=["real", "synthetic"], choices=["real", "synthetic"])
    ap.add_argument("--plot-only", action="store_true", help="redraw figures from the saved CSVs")
    args = ap.parse_args()
    cfg = load_config()

    out = data_path("figures").parent / "experiments"
    out.mkdir(parents=True, exist_ok=True)
    if args.plot_only:
        quart = pd.read_csv(out / "quartile_metrics.csv")
        runs = pd.read_csv(out / "run_metrics.csv")
    else:
        quart, runs = run_all(args.backend, args.datasets)
        quart.to_csv(out / "quartile_metrics.csv", index=False)
        runs.to_csv(out / "run_metrics.csv", index=False)
    plot_price_of_fairness(runs, str(data_path("figures", "price_of_fairness.png")))
    plot_value_of_correction(quart, runs, cfg["experiments"]["highlight_epsilon"],
                             str(data_path("figures", "value_of_correction.png")))
    cols = ["dataset", "label", "mean_wait_h", "p90_wait_h", "wait_ratio_worst_best", "gini_nta_wait",
            "utilisation", "true_unresolved_share", "true_unresolved_share_worst_q"]
    with pd.option_context("display.width", 220, "display.max_columns", 20):
        print(runs[[c for c in cols if c in runs]].round(3).to_string(index=False))


if __name__ == "__main__":
    main()
