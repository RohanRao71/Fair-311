"""Estimate each NTA's true heating-problem rate, correcting for reporting propensity.

Idea (repeat-report identification). A heat outage in a building is an *incident*; it
produces N >= 0 311 reports. We only observe incidents with N >= 1, but the *shape* of the
observed distribution of N — how often incidents get 1, 2, 3, ... reports — reveals the
probability of the unobserved N = 0 under a parametric model:

* ``zt_poisson``: N ~ Poisson(mu_i). Zero-truncated MLE solves
  mean(N | N >= 1) = mu / (1 - exp(-mu)); then P(unreported) = exp(-mu_i).
* ``zt_negbin``: N ~ NegBin(mu_i, k) with one dispersion k shared by all NTAs (profile MLE);
  P(unreported) = (k / (k + mu_i)) ** k.

The NTA's reporting probability is p_i = 1 - P(unreported) and its true incident count is
observed_incidents_i / p_i. Each NTA's histogram is partially pooled toward its income
quartile (``shrinkage_prior_incidents`` pseudo-incidents), which stabilises small NTAs.

Baselines:

* ``raw``: no correction, true = observed incidents.
* ``quartile_normalised``: complaints per renter household rescaled so every income quartile
  has the city-wide mean rate, i.e. *all* between-quartile differences are attributed to
  reporting behaviour (within-quartile differences are kept).

See ``docs/estimator.md``.

    uv run python -m estimate.underreporting
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Any, Literal

import numpy as np
import pandas as pd
from scipy.optimize import brentq, minimize_scalar
from scipy.special import gammaln

from common.config import data_path, load_config
from common.incidents import assign_incidents

log = logging.getLogger(__name__)

Method = Literal["raw", "quartile_normalised", "zt_poisson", "zt_negbin"]
METHODS: tuple[Method, ...] = ("raw", "quartile_normalised", "zt_poisson", "zt_negbin")


@dataclass(frozen=True)
class IncidentCounts:
    """Per-NTA inputs: metadata frame (one row per NTA) and report-count histograms.

    ``hist[i, n - 1]`` = number of incidents in NTA ``i`` with exactly ``n`` reports,
    ``n = 1 .. max_reports`` (larger counts censored into the last bin).
    """

    meta: pd.DataFrame  # nta_code, income_quartile, renter_households, n_incidents, n_reports
    hist: np.ndarray

    @property
    def n_values(self) -> np.ndarray:
        return np.arange(1, self.hist.shape[1] + 1, dtype=float)


def incident_counts(
    reports: pd.DataFrame, equity: pd.DataFrame, cfg: dict[str, Any] | None = None,
    *, already_grouped: bool = False,
) -> IncidentCounts:
    """Group reports into incidents and build per-NTA histograms for quartiled NTAs.

    ``reports`` needs ``nta_code`` and ``created_date`` plus either ``incident_id``
    (``already_grouped=True``) or the columns used by :func:`common.incidents.building_key`.
    """
    est = (cfg or load_config())["estimate"]
    df = reports if already_grouped else assign_incidents(reports, est["incident_gap_days"])
    eq = equity.dropna(subset=["income_quartile"]).copy()
    eq["income_quartile"] = eq["income_quartile"].astype(int)
    eq = eq[eq["renter_households"] > 0].sort_values("nta_code").reset_index(drop=True)

    per_inc = df[df["nta_code"].isin(eq["nta_code"])].groupby("incident_id").agg(
        nta_code=("nta_code", "first"), n=("nta_code", "size"))
    kmax = int(est["max_reports_per_incident"])
    per_inc["n"] = per_inc["n"].clip(upper=kmax)
    tab = pd.crosstab(per_inc["nta_code"], per_inc["n"]).reindex(
        index=eq["nta_code"], columns=range(1, kmax + 1), fill_value=0)
    hist = tab.to_numpy(dtype=float)
    meta = eq[["nta_code", "income_quartile", "renter_households"]].copy()
    meta["n_incidents"] = hist.sum(axis=1)
    meta["n_reports"] = (hist * np.arange(1, kmax + 1)).sum(axis=1)
    return IncidentCounts(meta=meta, hist=hist)


# --------------------------------------------------------------------------- pooling
def pooled_histograms(counts: IncidentCounts, prior_incidents: float) -> np.ndarray:
    """Add ``prior_incidents`` pseudo-incidents distributed like the NTA's quartile."""
    q = counts.meta["income_quartile"].to_numpy()
    out = counts.hist.copy()
    for quart in np.unique(q):
        rows = q == quart
        qh = counts.hist[rows].sum(axis=0)
        if qh.sum() > 0:
            out[rows] += prior_incidents * qh / qh.sum()
    return out


# --------------------------------------------------------------------------- ZT Poisson
def _zt_poisson_mean(mu: float) -> float:
    return mu / -np.expm1(-mu)


def fit_zt_poisson(hist: np.ndarray, n: np.ndarray, min_mu: float) -> np.ndarray:
    """Per-row MLE of mu for zero-truncated Poisson counts."""
    mus = np.empty(hist.shape[0])
    floor = _zt_poisson_mean(min_mu)
    for i, h in enumerate(hist):
        total = h.sum()
        ybar = (h * n).sum() / total if total > 0 else floor
        if ybar <= floor:
            mus[i] = min_mu
        else:
            mus[i] = brentq(lambda m, y=ybar: _zt_poisson_mean(m) - y, min_mu, 1e3)
    return mus


# --------------------------------------------------------------------------- ZT NegBin
def nb_p0(mu: np.ndarray, k: float) -> np.ndarray:
    return np.exp(k * (np.log(k) - np.log(k + mu)))


def _zt_nb_loglik(mu: np.ndarray, k: float, hist: np.ndarray, n: np.ndarray) -> np.ndarray:
    """Row-wise zero-truncated NB log-likelihood; ``mu`` has one entry per row."""
    mu_c = mu[:, None]
    logpmf = (gammaln(n + k) - gammaln(k) - gammaln(n + 1)
              + k * (np.log(k) - np.log(k + mu_c)) + n * (np.log(mu_c) - np.log(k + mu_c)))
    log_trunc = np.log(-np.expm1(k * (np.log(k) - np.log(k + mu))))
    return (hist * logpmf).sum(axis=1) - hist.sum(axis=1) * log_trunc


def _fit_mu_given_k(hist: np.ndarray, n: np.ndarray, k: float, min_mu: float,
                    iters: int = 70) -> np.ndarray:
    """Vectorised golden-section search on log(mu) for every row at once."""
    lo = np.full(hist.shape[0], np.log(min_mu))
    hi = np.full(hist.shape[0], np.log(200.0))
    g = (np.sqrt(5) - 1) / 2
    a, b = hi - g * (hi - lo), lo + g * (hi - lo)
    fa, fb = _zt_nb_loglik(np.exp(a), k, hist, n), _zt_nb_loglik(np.exp(b), k, hist, n)
    for _ in range(iters):
        left = fa > fb  # maximum lies in [lo, b]
        hi = np.where(left, b, hi)
        lo = np.where(left, lo, a)
        a_new = hi - g * (hi - lo)
        b_new = lo + g * (hi - lo)
        a, b = a_new, b_new
        fa, fb = _zt_nb_loglik(np.exp(a), k, hist, n), _zt_nb_loglik(np.exp(b), k, hist, n)
    return np.exp((lo + hi) / 2)


def fit_zt_negbin(hist: np.ndarray, n: np.ndarray, min_mu: float,
                  k_bounds: tuple[float, float]) -> tuple[np.ndarray, float]:
    """Profile MLE: shared dispersion ``k``, per-row means ``mu``."""
    def neg_profile(log_k: float) -> float:
        k = float(np.exp(log_k))
        mu = _fit_mu_given_k(hist, n, k, min_mu)
        return -float(_zt_nb_loglik(mu, k, hist, n).sum())

    res = minimize_scalar(neg_profile, bounds=tuple(np.log(k_bounds)), method="bounded",
                          options={"xatol": 1e-3})
    k = float(np.exp(res.x))
    if min(abs(k - k_bounds[0]) / k_bounds[0], abs(k - k_bounds[1]) / k_bounds[1]) < 0.05:
        log.warning("ZT-NB dispersion k=%.3g is at its search bound %s: P(unreported) is not "
                    "identified (heavy-tailed counts); treat zt_negbin estimates with caution", k, k_bounds)
    return _fit_mu_given_k(hist, n, k, min_mu), k


# --------------------------------------------------------------------------- estimate
def estimate(counts: IncidentCounts, method: Method, cfg: dict[str, Any] | None = None) -> pd.DataFrame:
    """Per-NTA estimates: ``p_report``, ``est_incidents``, ``est_rate_per_1k_rh``."""
    est_cfg = (cfg or load_config())["estimate"]
    meta = counts.meta
    obs = meta["n_incidents"].to_numpy(dtype=float)
    out = meta[["nta_code", "income_quartile", "renter_households", "n_incidents", "n_reports"]].copy()
    out["method"] = method
    mu = np.full(len(meta), np.nan)
    k = np.nan

    if method == "raw":
        p = np.ones(len(meta))
    elif method == "quartile_normalised":
        rh = meta["renter_households"].to_numpy(dtype=float)
        city_rate = obs.sum() / rh.sum()
        q_rate = meta.assign(o=obs).groupby("income_quartile")["o"].transform("sum") / \
            meta.groupby("income_quartile")["renter_households"].transform("sum")
        p = q_rate.to_numpy() / city_rate  # implied relative reporting propensity
    else:
        pooled = pooled_histograms(counts, est_cfg["shrinkage_prior_incidents"])
        if method == "zt_poisson":
            mu = fit_zt_poisson(pooled, counts.n_values, est_cfg["min_mu"])
            p = -np.expm1(-mu)
        elif method == "zt_negbin":
            mu, k = fit_zt_negbin(pooled, counts.n_values, est_cfg["min_mu"], tuple(est_cfg["nb_k_bounds"]))
            p = 1 - nb_p0(mu, k)
        else:
            raise ValueError(f"unknown method {method!r}")

    out["mu"] = mu
    out["nb_k"] = k
    out["p_report"] = p
    out["est_incidents"] = obs / p
    out["est_rate_per_1k_rh"] = out["est_incidents"] / meta["renter_households"] * 1000
    return out


def estimate_all(counts: IncidentCounts, cfg: dict[str, Any] | None = None,
                 methods: tuple[Method, ...] = METHODS) -> pd.DataFrame:
    return pd.concat([estimate(counts, m, cfg) for m in methods], ignore_index=True)


def quartile_summary(est: pd.DataFrame) -> pd.DataFrame:
    g = est.groupby(["method", "income_quartile"])
    s = pd.DataFrame({
        "observed_incidents": g["n_incidents"].sum(),
        "est_incidents": g["est_incidents"].sum(),
        "renter_households": g["renter_households"].sum(),
    })
    s["implied_p_report"] = s["observed_incidents"] / s["est_incidents"]
    s["est_rate_per_1k_rh"] = s["est_incidents"] / s["renter_households"] * 1000
    return s


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    cfg = load_config()
    reports = pd.read_parquet(data_path("processed", "heat_311_nta.parquet"))
    equity = pd.read_parquet(data_path("processed", "nta_equity.parquet"))
    frames = []
    for season, sub in reports.groupby("season"):
        counts = incident_counts(sub, equity, cfg)
        est = estimate_all(counts, cfg)
        est["season"] = season
        frames.append(est)
        k = est.loc[est["method"] == "zt_negbin", "nb_k"].iloc[0]
        print(f"\n=== season {season}  (ZT-NB dispersion k = {k:.2f}) ===")
        print(quartile_summary(est).round(3).to_string())
    out = pd.concat(frames, ignore_index=True)
    path = data_path("processed", "nta_demand_estimates.parquet")
    out.to_parquet(path, index=False)
    log.info("wrote %s", path)


if __name__ == "__main__":
    main()
