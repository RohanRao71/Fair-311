"""Verification of evaluation metrics (hand-computed) and of the statistics helpers."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from evaluate.datasets import RunData, window
from evaluate.metrics import compute, failure_series, gini, report_waits
from evaluate.simulator import SimLog, simulate
from evaluate.stats import bootstrap_ci, holm, paired_vs_baseline, wilcoxon_p
from optimize.dispatch_lp import DispatchParams, dispatch

H = 3_600_000
EQUITY = pd.DataFrame({"nta_code": ["A", "B"], "income_quartile": [1, 4], "renter_households": [1.0, 1.0]})


def run(reports: list[tuple[int, str, str]], end_h: int = 200) -> RunData:
    df = pd.DataFrame(reports, columns=["ts_ms", "nta_code", "incident_key"])
    df["income_quartile"] = df["nta_code"].map({"A": 1, "B": 4})
    df["unique_key"] = range(len(df))
    return RunData("t", df, EQUITY, {}, 0, end_h * H)


def resolution(key: str, nta: str, at_h: int, report_h: list[int]) -> dict:
    return {"type": "RESOLUTION", "run_id": "t", "cycle_id": 0, "ts_ms": at_h * H, "nta_code": nta,
            "incident_key": key, "report_ts_ms": [h * H for h in report_h]}


def test_waits_sla_and_gaps_hand_computed() -> None:
    # A1 reported at 0h and 10h, closed at 20h (waits 20, 10); B1 at 0h closed at 100h (wait 100);
    # B2 at 50h never closed -> censored at season end 200h (wait 150)
    r = run([(0, "A", "A1"), (10 * H, "A", "A1"), (0, "B", "B1"), (50 * H, "B", "B2")])
    log = SimLog(assignments=[{"cycle_ts_ms": 0, "allocations": []}] * 2,
                 resolutions=[resolution("A1", "A", 20, [0, 10]), resolution("B1", "B", 100, [0])])
    m = compute(r, log, capacity=1, hit_rate=0.5, sla_hours=72)
    q = m.quartile.set_index("income_quartile")
    assert q.loc[1, "mean_wait_h"] == pytest.approx(15.0)
    assert q.loc[4, "mean_wait_h"] == pytest.approx(125.0)
    assert q.loc[4, "sla_fail_share"] == pytest.approx(1.0)  # 100h and 150h > 72h
    assert q.loc[1, "sla_fail_share"] == pytest.approx(0.0)
    assert m.run["mean_wait_h"] == pytest.approx((20 + 10 + 100 + 150) / 4)
    assert m.run["sla_fail_share_gap"] == pytest.approx(1.0)
    assert m.run["mean_wait_h_ratio"] == pytest.approx(125 / 15)
    assert m.run["unresolved_report_share"] == pytest.approx(0.25)
    assert m.run["utilisation"] == pytest.approx(2 / (1 * 2))


def test_never_served_report_is_an_sla_failure_even_if_censored_early() -> None:
    # A1 reported 10h before the end and never served: censored wait 10h < 72h, still a failure
    r = run([(190 * H, "A", "A1"), (0, "B", "B1")])
    log = SimLog(assignments=[{"cycle_ts_ms": 0, "allocations": []}],
                 resolutions=[resolution("B1", "B", 5, [0])])
    m = compute(r, log, capacity=1, hit_rate=0.5, sla_hours=72)
    q = m.quartile.set_index("income_quartile")
    assert q.loc[1, "sla_fail_share"] == pytest.approx(1.0)
    assert q.loc[4, "sla_fail_share"] == pytest.approx(0.0)


def test_metric_window_counts_only_measured_reports() -> None:
    r = run([(0, "A", "A1"), (30 * H, "A", "A2"), (90 * H, "B", "B1")])
    w = window(r, 24 * H, 48 * H, warmup_ms=24 * H, drain_ms=24 * H)
    assert len(w.reports) == 2  # replay [0, 72h): the 90h report is outside
    waits = report_waits(w, SimLog())
    assert waits["incident_key"].tolist() == ["A2"]  # only [24h, 48h) is measured
    assert waits["wait_h"].iloc[0] == pytest.approx(72 - 30)  # censored at replay end


def test_failure_series_counts_open_and_late_reports() -> None:
    r = run([(0, "A", "A1"), (0, "B", "B1")])
    log = SimLog(assignments=[{"cycle_ts_ms": h * H, "allocations": []} for h in (4, 80, 120)],
                 resolutions=[resolution("A1", "A", 100, [0])])
    s = failure_series(r, log, sla_hours=72).set_index(["cycle_ts_ms", "income_quartile"])
    assert s.loc[(4 * H, 1), "open_reports"] == 1 and s.loc[(4 * H, 1), "over_sla_reports"] == 0
    assert s.loc[(80 * H, 4), "over_sla_reports"] == 1
    assert s.loc[(120 * H, 1), "open_reports"] == 0  # closed at 100h


def test_gini() -> None:
    assert gini(np.array([1.0, 1.0, 1.0])) == pytest.approx(0.0)
    assert gini(np.array([0.0, 0.0, 0.0, 4.0])) == pytest.approx(0.75)


def test_bootstrap_ci_brackets_mean_and_degenerates_for_constants() -> None:
    rng = np.random.default_rng(0)
    x = rng.normal(10, 1, 50)
    lo, hi = bootstrap_ci(x, 2000, 0.95, rng)
    assert lo < x.mean() < hi
    assert bootstrap_ci([3.0, 3.0, 3.0], 100, 0.95, rng) == (3.0, 3.0)


def test_wilcoxon_and_holm_known_values() -> None:
    assert wilcoxon_p([1, 2, 3, 4, 5, 6, 7, 8]) == pytest.approx(2 / 256)  # exact: all 8 positive
    assert wilcoxon_p([0.0, 0.0]) == 1.0
    assert holm([0.01, 0.04, 0.03]) == pytest.approx([0.03, 0.06, 0.06])


def test_paired_vs_baseline() -> None:
    df = pd.DataFrame({"unit": list(range(8)) * 2, "policy": ["base"] * 8 + ["new"] * 8,
                       "m": [10.0] * 8 + [9.0, 8.0, 9.5, 9.0, 8.5, 9.0, 9.2, 8.8]})
    t = paired_vs_baseline(df, "unit", "policy", "base", ["m"], 1000, 0.95, 0).iloc[0]
    assert t["wins"] == 8 and t["losses"] == 0
    assert t["diff_mean"] == pytest.approx(np.mean([9.0, 8.0, 9.5, 9.0, 8.5, 9.0, 9.2, 8.8]) - 10)
    assert t["diff_ci_hi"] < 0
    assert t["wilcoxon_p"] < 0.01


def test_paired_vs_baseline_rejects_unknown_baseline() -> None:
    """A misspelt baseline must fail loudly, not yield n = 0 comparisons with p = 1."""
    df = pd.DataFrame({"unit": [0, 1], "policy": ["base", "new"], "m": [1.0, 2.0]})
    with pytest.raises(ValueError, match="baseline"):
        paired_vs_baseline(df, "unit", "policy", "efficiency_lp", ["m"], 100, 0.95, 0)


def test_replay_is_deterministic() -> None:
    rng = np.random.default_rng(3)
    ts = np.sort(rng.integers(0, 10 * 24 * H, 400))
    events = [(int(t), str(rng.choice(["A", "B"])), f"b{rng.integers(0, 60)}") for t in ts]
    prm = DispatchParams.from_config(policy="fair_lp", demand_source="corrected", epsilon=0.1, capacity=6)
    p = {"A": 0.4, "B": 0.8}
    runs = [simulate(events, lambda r: dispatch(r, prm, p), "d", 4 * H, {"A": (1, 1.0), "B": (4, 1.0)},
                     keep_snapshots=True) for _ in range(2)]
    assert runs[0].snapshots == runs[1].snapshots
    assert runs[0].assignments == runs[1].assignments
    assert runs[0].resolutions == runs[1].resolutions
