"""Estimator recovery on simulated count data, plus incident grouping and resolution rules."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from common.incidents import assign_incidents
from common.resolutions import classify_resolution
from estimate.underreporting import IncidentCounts, estimate, fit_zt_negbin, fit_zt_poisson, nb_p0

CFG = {"estimate": {"shrinkage_prior_incidents": 0, "min_mu": 0.05, "nb_k_bounds": [0.05, 50.0],
                    "max_reports_per_incident": 40, "incident_gap_days": 3}}


def hist_of(counts: np.ndarray, kmax: int = 40) -> np.ndarray:
    c = counts[counts > 0].clip(max=kmax)
    return np.bincount(c, minlength=kmax + 1)[1:].astype(float)


def test_zt_poisson_recovers_mean() -> None:
    rng = np.random.default_rng(0)
    h = np.vstack([hist_of(rng.poisson(mu, 50_000)) for mu in (0.5, 1.5)])
    mus = fit_zt_poisson(h, np.arange(1, 41, dtype=float), 0.05)
    assert mus == pytest.approx([0.5, 1.5], rel=0.03)


def test_zt_negbin_recovers_mean_and_dispersion() -> None:
    rng = np.random.default_rng(1)
    k = 1.5
    rows = []
    for mu in (0.6, 1.2, 2.0):
        lam = rng.gamma(k, mu / k, 40_000)
        rows.append(hist_of(rng.poisson(lam)))
    mus, k_hat = fit_zt_negbin(np.vstack(rows), np.arange(1, 41, dtype=float), 0.05, (0.05, 50.0))
    assert k_hat == pytest.approx(k, rel=0.15)
    p_true = 1 - nb_p0(np.array([0.6, 1.2, 2.0]), k)
    assert 1 - nb_p0(mus, k_hat) == pytest.approx(p_true, abs=0.03)


def test_raw_and_quartile_normalised_baselines() -> None:
    meta = pd.DataFrame({"nta_code": ["a", "b", "c"], "income_quartile": [1, 1, 4],
                         "renter_households": [1000.0, 1000.0, 1000.0],
                         "n_incidents": [30.0, 10.0, 10.0], "n_reports": [60.0, 20.0, 10.0]})
    counts = IncidentCounts(meta=meta, hist=np.zeros((3, 40)))
    raw = estimate(counts, "raw", CFG)
    assert raw["est_incidents"].tolist() == [30.0, 10.0, 10.0]
    qn = estimate(counts, "quartile_normalised", CFG)
    # city rate = 50/3000; Q1 rate 40/2000 -> scaled to the city rate, Q4 10/1000 -> scaled up
    rates = qn.groupby("income_quartile")["est_incidents"].sum() / [2000, 1000]
    assert rates.to_numpy() == pytest.approx([50 / 3000] * 2)
    assert qn.loc[0, "est_incidents"] / qn.loc[1, "est_incidents"] == pytest.approx(3.0)  # within-quartile kept


def test_incident_chaining_by_gap() -> None:
    df = pd.DataFrame({
        "bbl": ["1", "1", "1", "2", None],
        "borough": ["BRONX"] * 5,
        "incident_address": ["x", "x", "x", "y", "10  main st"],
        "created_date": pd.to_datetime(["2024-01-01", "2024-01-03", "2024-01-10", "2024-01-01", "2024-01-01"]),
    })
    out = assign_incidents(df, gap_days=3)
    per_key = out.groupby("incident_key")["incident_id"].nunique()
    assert per_key["1"] == 2 and per_key["2"] == 1
    assert "A:BRONX|10 MAIN ST" in per_key.index


def test_resolution_rules_first_match_wins() -> None:
    s = pd.Series([
        "The complaint you filed is a duplicate of a condition already reported by another tenant.",
        "...was not able to gain access to your apartment ... However, HPD was able to verify that heat "
        "or hot water was inadequate by inspecting another apartment and a violation was issued.",
        "...was not able to gain access to your apartment or others in the building...",
        "HPD called the telephone number on file. Someone at that number indicated that the "
        "condition was corrected.",
        None,
    ])
    assert classify_resolution(s).tolist() == ["duplicate", "violation_issued", "no_access",
                                               "condition_corrected", "missing"]
