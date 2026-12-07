"""Feedback-loop study: does reporting collapse where service is poor, and can dispatch stop it?

Several consecutive semi-synthetic heating seasons. The true incidents are drawn from the same
distribution every season; only *reporting* changes. After each season, every NTA's reporting
probability moves on the logit scale with the service its residents received:

    logit p[t+1, i] = logit p[t, i] - beta * (f[t, i] - f_ref)

where ``f[t, i]`` is NTA i's share of reports that waited longer than the SLA or were never served,
and ``f_ref`` is the failure share residents tolerate (``experiments.feedback.tolerance``). Poor
service lowers reporting and good service raises it (the "custodianship" mechanism of O'Brien,
2018). ``p`` is clipped to ``[p_min, p_max]``. As in practice, the dispatcher of season t estimates
reporting rates from season t-1's reports (season 0: from a training season at the initial rates).

Every policy sees the same random draws (common random numbers per seed and season), so the
policies differ only through the feedback their own service creates.

    uv run python -m evaluate.feedback [--quick] [--workers N] [--plot-only]

Outputs: ``results/feedback_seasons.csv`` (per policy, seed, season and quartile; quartile 0 = all),
``results/feedback_summary.csv`` (means and bootstrap CIs over seeds, paired differences vs B) and
``figures/feedback_loop.png``.
"""

from __future__ import annotations

import argparse
import logging
import os
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from typing import Any

import numpy as np
import pandas as pd

from common.config import data_path, load_config
from estimate.synthetic import generate, onset_pool_from_reports, reporting_probabilities
from estimate.underreporting import incident_counts
from evaluate.datasets import _season_bounds, synthetic_run
from evaluate.metrics import QUARTILES, compute
from evaluate.run_experiments import PolicySpec, default_setting, replay
from evaluate.stats import bootstrap_ci

log = logging.getLogger(__name__)
SEED_STRIDE = 7_919  # keeps feedback seeds apart from the main study's replicate seeds


def _logit(p: float) -> float:
    return float(np.log(p / (1 - p)))


def update_reporting(p: dict[str, float], fail: pd.Series, beta: float, tolerance: float,
                     p_min: float, p_max: float) -> dict[str, float]:
    """One season of feedback: NTAs with no measured reports keep their probability."""
    out = dict(p)
    for code, f in fail.dropna().items():
        if code in out:
            z = _logit(out[code]) - beta * (float(f) - tolerance)
            out[code] = float(np.clip(1 / (1 + np.exp(-z)), p_min, p_max))
    return out


def run_chain(key: str, seed: int, n_seasons: int) -> pd.DataFrame:
    """All seasons of one policy and seed; one row per season x quartile (0 = all quartiles)."""
    cfg = load_config()
    fb, scfg = cfg["experiments"]["feedback"], cfg["synthetic"]
    spec = PolicySpec.parse(key)
    all_reports = pd.read_parquet(data_path("processed", "heat_311_nta.parquet"))
    equity = pd.read_parquet(data_path("processed", "nta_equity.parquet"))
    rep = all_reports[all_reports["season"] == scfg["season"]]
    counts = incident_counts(rep, equity, cfg)
    pool, bounds = onset_pool_from_reports(rep), _season_bounds(cfg, scfg["season"])
    meta = counts.meta.reset_index(drop=True)
    p = dict(zip(meta["nta_code"], reporting_probabilities(meta, scfg), strict=True))
    base = scfg["seed"] * 1_000_003 + SEED_STRIDE * (seed + 1)
    scenario = scfg["scenario_for_dispatch"]
    train = generate(counts, pool, bounds, scenario, base, cfg, p)
    setting = default_setting(cfg)
    rows: list[dict[str, Any]] = []
    for t in range(n_seasons):
        test = generate(counts, pool, bounds, scenario, base + 1 + t, cfg, p)
        run = synthetic_run(test, train, meta, equity, bounds, cfg, name=f"fb-s{seed}-t{t}")
        sim_log, params = replay(run, spec, setting, cfg=cfg)
        m = compute(run, sim_log, params.capacity, cfg["dispatch"]["proactive_hit_rate"], seed=base + t,
                    sla_hours=cfg["experiments"]["sla_hours"])
        inc = test.incidents
        p_q = inc.groupby("income_quartile")["p_report_true"].mean()  # incident-weighted true reporting
        meta_row = {"policy_key": spec.key, "label": spec.label, "family": spec.family, "seed": seed, "season": t}
        rows.append({**meta_row, "income_quartile": 0, "p_report_true": float(inc["p_report_true"].mean()),
                     **{k: m.run.get(k) for k in ("true_unresolved_share", "true_unresolved_share_worst_q",
                                                   "true_unresolved_share_gap", "sla_fail_share",
                                                   "sla_fail_share_gap", "reports")}})
        qt = m.quartile.set_index("income_quartile")
        for q in QUARTILES:
            rows.append({**meta_row, "income_quartile": q, "p_report_true": float(p_q.get(q, np.nan)),
                         "true_unresolved_share": qt.loc[q, "true_unresolved_share"],
                         "sla_fail_share": qt.loc[q, "sla_fail_share"], "reports": qt.loc[q, "reports"]})
        p = update_reporting(p, m.nta.set_index("nta_code")["sla_fail_share"], fb["beta"], fb["tolerance"],
                             fb["p_min"], fb["p_max"])
        train = test
    return pd.DataFrame(rows)


def policies(cfg: dict[str, Any]) -> list[str]:
    e = cfg["experiments"]["feedback"]["epsilon"]
    return ["efficiency_lp-raw", f"fair_lp-raw-e{e:g}", f"fair_lp-corrected-e{e:g}", "efficiency_lp-corrected"]


def summarise(df: pd.DataFrame, cfg: dict[str, Any]) -> pd.DataFrame:
    """Mean and bootstrap CI over seeds per policy, season and quartile; paired difference vs B."""
    bs = cfg["experiments"]["bootstrap"]
    rng = np.random.default_rng(bs["seed"])
    metrics = ["p_report_true", "true_unresolved_share", "true_unresolved_share_worst_q",
               "true_unresolved_share_gap", "sla_fail_share"]
    keys = ["season", "income_quartile", "seed"]
    base = df[df["policy_key"] == "efficiency_lp-raw"].set_index(keys)
    rows = []
    for (key, season, q), g in df.groupby(["policy_key", "season", "income_quartile"]):
        gi = g.set_index(keys)
        for m in metrics:
            x = gi[m].astype(float)
            if x.isna().all():
                continue
            lo, hi = bootstrap_ci(x.to_numpy(), bs["n_resamples"], bs["level"], rng)
            d = (x - base.loc[x.index, m].astype(float)).to_numpy()
            dlo, dhi = bootstrap_ci(d, bs["n_resamples"], bs["level"], rng)
            rows.append({"policy_key": key, "label": g["label"].iloc[0], "family": g["family"].iloc[0],
                         "season": season, "income_quartile": q, "metric": m, "mean": float(x.mean()),
                         "ci_lo": lo, "ci_hi": hi, "diff_vs_B": float(np.nanmean(d)), "diff_ci_lo": dlo,
                         "diff_ci_hi": dhi, "wins_vs_B": int((d < 0).sum()), "n": int(x.notna().sum())})
    return pd.DataFrame(rows)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    logging.getLogger("estimate.underreporting").setLevel(logging.ERROR)
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--quick", action="store_true", help="2 seeds x 2 seasons: smoke test")
    ap.add_argument("--workers", type=int)
    ap.add_argument("--plot-only", action="store_true")
    args = ap.parse_args()
    cfg = load_config()
    fb = cfg["experiments"]["feedback"]
    out = data_path("results")
    if args.plot_only:
        df = pd.read_csv(out / "feedback_seasons.csv")
    else:
        n_seeds, n_seasons = (2, 2) if args.quick else (fb["seeds"], fb["seasons"])
        jobs = [(k, s) for s in range(n_seeds) for k in policies(cfg)]
        workers = args.workers or cfg["experiments"]["workers"] or max(1, (os.cpu_count() or 2) - 2)
        t0, frames = time.time(), []
        with ProcessPoolExecutor(max_workers=workers) as pool:
            futures = {pool.submit(run_chain, k, s, n_seasons): (k, s) for k, s in jobs}
            for i, f in enumerate(as_completed(futures), 1):
                frames.append(f.result())
                log.info("[%d/%d %.0fs] %s seed %d done", i, len(jobs), time.time() - t0, *futures[f])
        df = pd.concat(frames, ignore_index=True).sort_values(["policy_key", "seed", "season", "income_quartile"])
        df.to_csv(out / "feedback_seasons.csv", index=False)
    summary = summarise(df, cfg)
    summary.to_csv(out / "feedback_summary.csv", index=False)
    from evaluate import figures

    figures.feedback_loop(summary, cfg)
    last = summary[(summary["season"] == summary["season"].max())]
    show = last[((last["income_quartile"] == 1) & (last["metric"] == "p_report_true"))
                | ((last["income_quartile"] == 0) & last["metric"].isin(["true_unresolved_share_worst_q",
                                                                           "true_unresolved_share_gap"]))]
    print(show[["label", "metric", "income_quartile", "mean", "diff_vs_B", "diff_ci_lo", "diff_ci_hi",
                "wins_vs_B", "n"]].round(4).to_string(index=False))


if __name__ == "__main__":
    main()
