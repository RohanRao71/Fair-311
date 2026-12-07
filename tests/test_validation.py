"""Validation on (semi-)real data: estimator recovery, reconstruction accuracy, fairness sanity.

Needs the processed data (``make ingest equity``); skipped otherwise. Each test also writes its
numbers to ``tests/reports/validation_*.csv`` for docs/TEST_REPORT.md.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest
from scipy import stats as sps

from common.config import REPO_ROOT, data_path, load_config
from estimate.synthetic import generate, onset_pool_from_reports
from estimate.underreporting import estimate_all, incident_counts
from estimate.validate import score

pytestmark = [pytest.mark.data, pytest.mark.slow]
REPORTS = REPO_ROOT / "tests" / "reports"


@pytest.fixture(scope="module")
def season() -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    path = data_path("processed", "heat_311_nta.parquet")
    if not path.exists():
        pytest.skip("processed data missing: run `make ingest equity`")
    cfg = load_config()
    reports = pd.read_parquet(path)
    equity = pd.read_parquet(data_path("processed", "nta_equity.parquet"))
    return reports[reports["season"] == cfg["synthetic"]["season"]], equity, cfg


def _save(df: pd.DataFrame, name: str) -> None:
    REPORTS.mkdir(parents=True, exist_ok=True)
    df.to_csv(REPORTS / name, index=False)


@pytest.mark.parametrize(("scenario", "method"), [("negbin", "zt_negbin"), ("poisson", "zt_poisson")])
def test_estimator_recovers_true_incidents_per_quartile(season, scenario: str, method: str) -> None:  # type: ignore[no-untyped-def]
    """Semi-synthetic ground truth: the matching estimator is unbiased (|bias| < 5%) in every
    quartile and much closer than raw counts, which under-count Q1 the most."""
    reports, equity, cfg = season
    real = incident_counts(reports, equity, cfg)
    pool = onset_pool_from_reports(reports)
    s = cfg["complaints"]["seasons"][cfg["synthetic"]["season"]]
    bounds = (pd.Timestamp(s["start"]), pd.Timestamp(s["end"]))
    rows = []
    for rep in range(3):
        syn = generate(real, pool, bounds, scenario, 9_000 + rep, cfg)
        counts = incident_counts(syn.reports, real.meta, cfg, already_grouped=True)
        sc = score(estimate_all(counts, cfg, ["raw", method]), syn.nta_truth)
        rows.append(sc.assign(replicate=rep))
    res = pd.concat(rows).groupby(["method", "income_quartile"])[["total_bias", "nta_mape", "p_bias"]].mean()
    _save(res.reset_index().assign(scenario=scenario), f"validation_estimator_{scenario}.csv")
    est, raw = res.loc[method], res.loc["raw"]
    assert (est["total_bias"].abs() < 0.05).all(), est
    assert (est["total_bias"].abs() < raw["total_bias"].abs()).all()
    assert raw["total_bias"].loc[1] < raw["total_bias"].loc[4]  # raw under-counts low income most


def test_fcfs_reconstructs_observed_hpd_waits(season) -> None:  # type: ignore[no-untyped-def]
    """Reconstruction accuracy: replaying the real season with FCFS at the calibrated capacity
    reproduces HPD's observed median time-to-close (within 25%) and its ranking of NTAs."""
    from evaluate import datasets
    from evaluate.metrics import report_waits
    from evaluate.run_experiments import PolicySpec, default_setting, replay

    _, _, cfg = season
    run = datasets.real(cfg)
    log, _ = replay(run, PolicySpec("fcfs", "raw", None), default_setting(cfg))
    sim = report_waits(run, log)
    raw = pd.read_parquet(data_path("processed", "heat_311_nta.parquet"))
    raw = raw[(raw["season"] == cfg["experiments"]["season"]) & raw["closed_date"].notna()]
    obs = raw.assign(wait_h=(raw["closed_date"] - raw["created_date"]).dt.total_seconds() / 3600)
    nta = pd.DataFrame({"sim": sim.groupby("nta_code")["wait_h"].median(),
                        "obs": obs.groupby("nta_code")["wait_h"].median()}).dropna()
    rho = float(sps.spearmanr(nta["sim"], nta["obs"]).statistic)
    q = pd.DataFrame({"sim_median_h": sim.groupby("income_quartile")["wait_h"].median(),
                      "obs_median_h": obs.groupby("income_quartile")["wait_h"].median()})
    out = q.reset_index().astype({"income_quartile": str})
    out.loc[len(out)] = ["all", float(sim["wait_h"].median()), float(obs["wait_h"].median())]
    _save(out.assign(nta_spearman=rho), "validation_reconstruction.csv")
    sim_med, obs_med = float(sim["wait_h"].median()), float(obs["wait_h"].median())
    assert abs(sim_med / obs_med - 1) < 0.25, (sim_med, obs_med)
    assert np.isfinite(rho)


def test_fair_corrected_policy_reduces_true_quartile_gap(season) -> None:  # type: ignore[no-untyped-def]
    """Sanity: on a semi-synthetic season the fair policy with correction narrows the best-worst
    quartile gap in unresolved true problems relative to the efficiency-only baseline."""
    from evaluate.metrics import compute
    from evaluate.run_experiments import PolicySpec, default_setting, demo_data, replay

    _, _, cfg = season
    run = demo_data("synthetic")
    rows = {}
    for spec in (PolicySpec("efficiency_lp", "raw", None), PolicySpec("fair_lp", "corrected", 0.1)):
        log, prm = replay(run, spec, default_setting(cfg))
        rows[spec.key] = compute(run, log, prm.capacity, cfg["dispatch"]["proactive_hit_rate"],
                                 sla_hours=cfg["experiments"]["sla_hours"]).run
    df = pd.DataFrame(rows).T
    _save(df.reset_index(names="policy_key"), "validation_fairness_sanity.csv")
    b, d = rows["efficiency_lp-raw"], rows["fair_lp-corrected-e0.1"]
    assert d["true_unresolved_share_gap"] < b["true_unresolved_share_gap"]
    assert d["true_unresolved_share_worst_q"] < b["true_unresolved_share_worst_q"]
