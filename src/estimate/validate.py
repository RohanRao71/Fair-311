"""Semi-synthetic validation of the under-reporting estimators.

For each scenario and replicate: generate a season with known incidents and reporting
probabilities (lower in low-income NTAs), run every estimator on the synthetic reports,
and compare with the truth, per income quartile.

Metrics (per quartile, averaged over replicates):
* ``total_bias``  = sum(est incidents) / sum(true incidents) - 1
* ``nta_mape``    = mean over NTAs of |est - true| / true
* ``p_bias``      = mean over NTAs of (p_hat - p_true)

Outputs: ``reports/estimator_validation.csv`` and
``reports/figures/estimator_validation.png``.

    uv run python -m estimate.validate
"""

from __future__ import annotations

import logging

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from common.config import data_path, load_config
from common.plotting import CATEGORICAL, INK_2, set_style
from estimate.synthetic import Scenario, generate, onset_pool_from_reports
from estimate.underreporting import METHODS, estimate_all, incident_counts

log = logging.getLogger(__name__)
METHOD_LABELS = {"raw": "Raw counts", "quartile_normalised": "Quartile-normalised",
                 "zt_poisson": "ZT-Poisson", "zt_negbin": "ZT-NegBin"}


def score(est: pd.DataFrame, truth: pd.DataFrame) -> pd.DataFrame:
    df = est.merge(truth[["nta_code", "true_incidents", "p_report_true"]], on="nta_code")
    df["abs_pct_err"] = (df["est_incidents"] - df["true_incidents"]).abs() / df["true_incidents"].clip(lower=1)
    df["p_err"] = df["p_report"] - df["p_report_true"]
    g = df.groupby(["method", "income_quartile"])
    return pd.DataFrame({
        "total_bias": g["est_incidents"].sum() / g["true_incidents"].sum() - 1,
        "nta_mape": g["abs_pct_err"].mean(),
        "p_bias": g["p_err"].mean(),
    }).reset_index()


def run() -> pd.DataFrame:
    cfg = load_config()
    scfg = cfg["synthetic"]
    season_name = scfg["season"]
    s = cfg["complaints"]["seasons"][season_name]
    season = (pd.Timestamp(s["start"]), pd.Timestamp(s["end"]))
    reports = pd.read_parquet(data_path("processed", "heat_311_nta.parquet"))
    reports = reports[reports["season"] == season_name]
    equity = pd.read_parquet(data_path("processed", "nta_equity.parquet"))
    real = incident_counts(reports, equity, cfg)
    pool = onset_pool_from_reports(reports)

    rows = []
    for scenario in scfg["scenarios"]:
        for rep in range(scfg["n_replicates"]):
            seed = scfg["seed"] * 1000 + rep
            syn = generate(real, pool, season, scenario, seed, cfg)
            counts = incident_counts(syn.reports, real.meta, cfg, already_grouped=True)
            sc = score(estimate_all(counts, cfg, METHODS), syn.nta_truth)
            sc["scenario"], sc["replicate"] = scenario, rep
            rows.append(sc)
        log.info("scenario %s done", scenario)
    return pd.concat(rows, ignore_index=True)


def summarise(res: pd.DataFrame) -> pd.DataFrame:
    return (res.groupby(["scenario", "method", "income_quartile"])[["total_bias", "nta_mape", "p_bias"]]
               .agg(["mean", "std"]).round(3))


def plot(res: pd.DataFrame, scenarios: list[Scenario], path: str) -> None:
    set_style()
    fig, axes = plt.subplots(1, len(scenarios), figsize=(4.0 * len(scenarios), 3.8), sharey=True)
    axes = np.atleast_1d(axes)
    m = res.groupby(["scenario", "method", "income_quartile"])["total_bias"].agg(["mean", "std"]).reset_index()
    offsets = np.linspace(-0.24, 0.24, len(METHODS))
    for ax, scen in zip(axes, scenarios, strict=True):
        ax.axhline(0, color=INK_2, lw=0.8)
        for j, meth in enumerate(METHODS):
            sub = m[(m["scenario"] == scen) & (m["method"] == meth)].sort_values("income_quartile")
            x = sub["income_quartile"].to_numpy() + offsets[j]
            ax.errorbar(x, sub["mean"] * 100, yerr=sub["std"] * 100, fmt="o", ms=6,
                        color=CATEGORICAL[j], mec="white", mew=0.8, elinewidth=1.2, capsize=0,
                        label=METHOD_LABELS[meth])
        ax.set_xticks([1, 2, 3, 4], ["Q1", "Q2", "Q3", "Q4"])
        ax.set_xlabel("Income quartile (Q1 = lowest)")
        ax.set_title(f"Reporting process: {scen}")
    axes[0].set_ylabel("Bias in total incidents (%)")
    axes[0].legend(loc="lower right", fontsize=8)
    fig.suptitle("Recovering true incident counts on semi-synthetic data (mean ± sd over replicates)",
                 x=0.01, ha="left", fontweight="bold")
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    cfg = load_config()
    res = run()
    out_dir = data_path("figures").parent
    res.to_csv(out_dir / "estimator_validation_raw.csv", index=False)
    summary = summarise(res)
    summary.to_csv(out_dir / "estimator_validation.csv")
    plot(res, cfg["synthetic"]["scenarios"], str(data_path("figures", "estimator_validation.png")))
    with pd.option_context("display.width", 200):
        print(summary.to_string())


if __name__ == "__main__":
    main()
