"""Semi-synthetic heating-complaint data with known incidents and reporting rates.

Real structure is kept: the NTAs, their renter households and income quartiles, their
relative problem rates, and the season's timing (cold snaps). Ground truth is synthetic:

1. True incident rate of NTA i = observed incidents_i / renter_households_i / p_q(i), so the
   geography of problems mirrors the real data after undoing the assumed reporting rates.
2. Incidents_i ~ Poisson(rate_i * renter_households_i); onset times are resampled from the
   real report times of the NTA's quartile; durations ~ Exponential(mean D).
3. Reporting probability p_i = logistic(logit(p_q) + N(0, sd)) — lower in low-income NTAs.
   Drawn from the fixed ``synthetic.seed`` so it is identical across replicates.
4. Reports per incident follow a scenario (``poisson``, ``negbin``, ``hurdle``) calibrated so
   that P(N >= 1) = p_i. Reports fall within the first ``min(D, incident_gap_days)`` of the
   incident so the incident-grouping rule recovers incidents exactly.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any, Literal

import numpy as np
import pandas as pd

from common.config import load_config
from estimate.underreporting import IncidentCounts

Scenario = Literal["poisson", "negbin", "hurdle"]


@dataclass(frozen=True)
class SyntheticData:
    reports: pd.DataFrame    # same columns as heat_311_nta + incident_key/incident_id
    incidents: pd.DataFrame  # one row per true incident, reported or not
    nta_truth: pd.DataFrame  # per NTA: true incidents, true p_report


def _logit(p: np.ndarray) -> np.ndarray:
    return np.log(p / (1 - p))


def _sample_reports(rng: np.random.Generator, scenario: Scenario, p: np.ndarray,
                    quart: np.ndarray, scfg: dict[str, Any]) -> np.ndarray:
    """Reports per incident with P(N >= 1) = p (elementwise)."""
    if scenario == "poisson":
        return rng.poisson(-np.log1p(-p))
    if scenario == "negbin":
        k = float(scfg["negbin_k"])
        mu = k * ((1 - p) ** (-1 / k) - 1)
        lam = rng.gamma(shape=k, scale=mu / k)  # gamma-Poisson mixture
        return rng.poisson(lam)
    if scenario == "hurdle":
        repeat = np.asarray(scfg["repeat_mean_by_quartile"], dtype=float)[quart - 1]
        reported = rng.random(len(p)) < p
        return np.where(reported, 1 + rng.poisson(repeat), 0)
    raise ValueError(f"unknown scenario {scenario!r}")


def reporting_probabilities(meta: pd.DataFrame, scfg: dict[str, Any]) -> np.ndarray:
    """Step 3: per-NTA reporting probability (rows of ``meta``), from the fixed config seed only."""
    p_q = np.asarray(scfg["report_prob_by_quartile"], dtype=float)[meta["income_quartile"].to_numpy(dtype=int) - 1]
    p_rng = np.random.default_rng(scfg["seed"])
    return 1 / (1 + np.exp(-(_logit(p_q) + p_rng.normal(0, scfg["nta_logit_noise_sd"], len(meta)))))


def generate(
    real_counts: IncidentCounts,
    onset_pool: dict[int, np.ndarray],
    season: tuple[pd.Timestamp, pd.Timestamp],
    scenario: Scenario,
    seed: int,
    cfg: dict[str, Any] | None = None,
    p_report: Mapping[str, float] | None = None,
) -> SyntheticData:
    """Generate one semi-synthetic season.

    ``onset_pool[q]`` holds real report timestamps (int64 ns) of quartile ``q`` used to
    resample incident onsets; ``season`` is ``[start, end)``. ``p_report`` (NTA -> probability)
    replaces the reporting probabilities of step 3 without changing the true incidents; the
    feedback-loop study uses it to let reporting respond to past service.
    """
    cfg = cfg or load_config()
    scfg, gap_days = cfg["synthetic"], cfg["estimate"]["incident_gap_days"]
    rng = np.random.default_rng(seed)
    meta = real_counts.meta.reset_index(drop=True)
    q = meta["income_quartile"].to_numpy(dtype=int)
    p_q = np.asarray(scfg["report_prob_by_quartile"], dtype=float)[q - 1]

    # 1-2: true incidents per NTA
    true_rate = meta["n_incidents"].to_numpy(dtype=float) / meta["renter_households"].to_numpy() / p_q
    n_inc = rng.poisson(true_rate * meta["renter_households"].to_numpy())
    # NTA reporting probabilities depend only on the fixed config seed, so different
    # replicates (e.g. an estimation season and an evaluation season) share the same truth.
    p_nta = reporting_probabilities(meta, scfg)
    if p_report is not None:
        p_nta = meta["nta_code"].map(p_report).fillna(pd.Series(p_nta)).to_numpy(dtype=float)

    nta_idx = np.repeat(np.arange(len(meta)), n_inc)
    inc_q = q[nta_idx]
    onset = np.empty(len(nta_idx), dtype=np.int64)
    for quart in np.unique(inc_q):
        rows = inc_q == quart
        onset[rows] = rng.choice(onset_pool[int(quart)], size=rows.sum())
    ns_per_day = 86_400 * 10**9
    duration = rng.exponential(scfg["incident_duration_days_mean"], len(nta_idx)) * ns_per_day
    n_rep = _sample_reports(rng, scenario, p_nta[nta_idx], inc_q, scfg)

    incidents = pd.DataFrame({
        "incident_id": np.arange(len(nta_idx)),
        "nta_code": meta["nta_code"].to_numpy()[nta_idx],
        "income_quartile": inc_q,
        "onset": pd.to_datetime(onset),
        "end": pd.to_datetime(onset + duration.astype(np.int64)),
        "n_reports": n_rep,
        "p_report_true": p_nta[nta_idx],
    })
    incidents["incident_key"] = "SYN:" + incidents["nta_code"] + ":" + incidents["incident_id"].astype(str)

    # 4: report timestamps. First report after an exponential delay; repeats spread
    # uniformly over the first min(duration, gap) of the incident.
    rep_inc = np.repeat(incidents.index.to_numpy(), n_rep)
    first_idx = np.r_[0, np.cumsum(n_rep)[:-1]][n_rep > 0]
    delay = rng.exponential(scfg["first_report_delay_hours_mean"], len(rep_inc)) * 3600 * 10**9
    window = np.minimum(duration[rep_inc], gap_days * ns_per_day * 0.99)
    offset = rng.uniform(0, 1, len(rep_inc)) * window
    offset[first_idx] = np.minimum(delay, window)[first_idx]
    ts = onset[rep_inc] + offset
    reports = pd.DataFrame({
        "unique_key": [f"S{seed}-{i}" for i in range(len(rep_inc))],
        "created_date": pd.to_datetime(ts.astype(np.int64)),
        "closed_date": pd.NaT,
        "incident_address": pd.NA,
        "bbl": pd.NA,
        "latitude": np.nan,
        "longitude": np.nan,
        "borough": pd.NA,
        "nta_code": incidents["nta_code"].to_numpy()[rep_inc],
        "income_quartile": inc_q[rep_inc],
        "incident_key": incidents["incident_key"].to_numpy()[rep_inc],
        "incident_id": rep_inc,
    })
    start, end = season
    reports = reports[(reports["created_date"] >= start) & (reports["created_date"] < end)]
    reports = reports.sort_values("created_date").reset_index(drop=True)

    nta_truth = meta[["nta_code", "income_quartile", "renter_households"]].copy()
    nta_truth["true_incidents"] = n_inc
    nta_truth["p_report_true"] = p_nta
    return SyntheticData(reports=reports, incidents=incidents, nta_truth=nta_truth)


def onset_pool_from_reports(reports: pd.DataFrame) -> dict[int, np.ndarray]:
    r = reports.dropna(subset=["income_quartile", "created_date"])
    return {int(q): g["created_date"].to_numpy().astype("datetime64[ns]").astype(np.int64)
            for q, g in r.groupby("income_quartile")}
