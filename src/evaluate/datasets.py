"""Inputs for one replayed season: reports, equity, reporting-rate estimates and (optionally) truth.

* ``real``: the configured experiment season; reporting rates for corrected demand are
  estimated on the *other* (earlier) season, so no information from the replayed season leaks.
* ``synthetic``: a semi-synthetic evaluation season; reporting rates are estimated on an
  independent synthetic estimation season sharing the same true NTA reporting probabilities.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Any

import numpy as np
import pandas as pd

from common.config import data_path, load_config
from common.incidents import building_key
from estimate.synthetic import SyntheticData, generate, onset_pool_from_reports
from estimate.underreporting import estimate, incident_counts


@dataclass(frozen=True)
class RunData:
    name: str
    reports: pd.DataFrame          # ts_ms, nta_code, incident_key, income_quartile, unique_key
    equity: pd.DataFrame           # nta_equity table
    p_report: dict[str, float]     # per-NTA reporting probability for corrected demand
    season_start_ms: int
    season_end_ms: int
    truth: pd.DataFrame | None = None  # synthetic incidents (incident_key, onset/end, n_reports, ...)
    # metrics only count reports / true incidents starting in [metric_start_ms, metric_end_ms);
    # None = the whole replay (see :func:`window`)
    metric_start_ms: int | None = None
    metric_end_ms: int | None = None

    @property
    def metric_bounds(self) -> tuple[int, int]:
        lo = self.season_start_ms if self.metric_start_ms is None else self.metric_start_ms
        hi = self.season_end_ms if self.metric_end_ms is None else self.metric_end_ms
        return lo, hi

    @property
    def equity_map(self) -> dict[str, tuple[int | None, float | None]]:
        q = self.equity["income_quartile"]
        return {c: (int(v) if pd.notna(v) else None, float(rh) if pd.notna(rh) else None)
                for c, v, rh in zip(self.equity["nta_code"], q, self.equity["renter_households"], strict=True)}

    def events(self) -> list[tuple[int, str, str]]:
        r = self.reports
        return list(zip(r["ts_ms"].tolist(), r["nta_code"].tolist(), r["incident_key"].tolist(), strict=True))


def window(run: RunData, start_ms: int, end_ms: int, warmup_ms: int = 0, drain_ms: int = 0,
           name: str | None = None) -> RunData:
    """Cut a fixed replay period out of a season.

    The replay covers ``[start - warmup, end + drain)`` so the backlog is realistic when the
    measured period starts and reports near its end still get a chance to be served; metrics only
    count reports (and true incidents) created in ``[start, end)``.
    """
    lo, hi = start_ms - warmup_ms, end_ms + drain_ms
    rep = run.reports[(run.reports["ts_ms"] >= lo) & (run.reports["ts_ms"] < hi)].reset_index(drop=True)
    truth = None
    if run.truth is not None:
        t = run.truth
        truth = t[(t["onset_ms"] >= lo) & (t["onset_ms"] < hi)].reset_index(drop=True)
    return replace(run, name=name or run.name, reports=rep, truth=truth, season_start_ms=lo, season_end_ms=hi,
                   metric_start_ms=start_ms, metric_end_ms=end_ms)


def fixed_windows(run: RunData, n: int, length_days: int) -> list[tuple[int, int]]:
    """``n`` consecutive non-overlapping windows of ``length_days`` from the season start."""
    step = length_days * 86_400_000
    out = [(run.season_start_ms + i * step, run.season_start_ms + (i + 1) * step) for i in range(n)]
    if out and out[-1][1] > run.season_end_ms:
        raise ValueError(f"{n} windows of {length_days} days do not fit in the season")
    return out


def to_ms(s: pd.Series) -> pd.Series:
    """Naive local timestamps -> epoch ms of the same wall-clock time read as UTC."""
    return s.astype("datetime64[ns]").astype("int64") // 1_000_000


def _season_bounds(cfg: dict[str, Any], season: str) -> tuple[pd.Timestamp, pd.Timestamp]:
    s = cfg["complaints"]["seasons"][season]
    return pd.Timestamp(s["start"]), pd.Timestamp(s["end"])


def _finish(reports: pd.DataFrame) -> pd.DataFrame:
    out = reports.dropna(subset=["nta_code", "created_date"]).copy()
    out["ts_ms"] = to_ms(out["created_date"])
    out = out.sort_values(["ts_ms", "unique_key"], kind="stable").reset_index(drop=True)
    return out[["ts_ms", "nta_code", "incident_key", "income_quartile", "unique_key"]]


def real(cfg: dict[str, Any] | None = None) -> RunData:
    cfg = cfg or load_config()
    season = cfg["experiments"]["season"]
    all_reports = pd.read_parquet(data_path("processed", "heat_311_nta.parquet"))
    equity = pd.read_parquet(data_path("processed", "nta_equity.parquet"))
    rep = all_reports[all_reports["season"] == season].copy()
    rep["incident_key"] = building_key(rep)

    others = [s for s in cfg["complaints"]["seasons"] if s < season]
    if not others:
        raise ValueError(f"no season before {season} to estimate reporting rates on")
    train = all_reports[all_reports["season"] == max(others)]
    est = estimate(incident_counts(train, equity, cfg), cfg["estimate"]["method_for_dispatch"]["real"], cfg)
    start, end = _season_bounds(cfg, season)
    return RunData("real", _finish(rep), equity, dict(zip(est["nta_code"], est["p_report"], strict=True)),
                   int(to_ms(pd.Series([start])).iloc[0]), int(to_ms(pd.Series([end])).iloc[0]))


def synthetic(cfg: dict[str, Any] | None = None, replicate: int = 0) -> RunData:
    cfg = cfg or load_config()
    scfg = cfg["synthetic"]
    season = scfg["season"]
    all_reports = pd.read_parquet(data_path("processed", "heat_311_nta.parquet"))
    equity = pd.read_parquet(data_path("processed", "nta_equity.parquet"))
    rep = all_reports[all_reports["season"] == season]
    real_counts = incident_counts(rep, equity, cfg)
    pool = onset_pool_from_reports(rep)
    bounds = _season_bounds(cfg, season)
    scenario = scfg["scenario_for_dispatch"]

    base = scfg["seed"] * 1_000_003
    train = generate(real_counts, pool, bounds, scenario, base + 2 * replicate, cfg)
    test = generate(real_counts, pool, bounds, scenario, base + 2 * replicate + 1, cfg)
    return synthetic_run(test, train, real_counts.meta, equity, bounds, cfg)


def synthetic_run(test: SyntheticData, train: SyntheticData, meta: pd.DataFrame, equity: pd.DataFrame,
                  bounds: tuple[pd.Timestamp, pd.Timestamp], cfg: dict[str, Any],
                  name: str = "synthetic") -> RunData:
    """RunData for evaluation season ``test``, with reporting rates estimated on season ``train``."""
    est = estimate(incident_counts(train.reports, meta, cfg, already_grouped=True),
                   cfg["estimate"]["method_for_dispatch"]["synthetic"], cfg)
    truth = test.incidents.copy()
    truth["onset_ms"] = to_ms(truth["onset"])
    truth["end_ms"] = to_ms(truth["end"])
    start_ms, end_ms = (int(to_ms(pd.Series([b])).iloc[0]) for b in bounds)
    truth = truth[(truth["onset_ms"] >= start_ms) & (truth["onset_ms"] < end_ms)].reset_index(drop=True)
    reports = test.reports.assign(income_quartile=test.reports["income_quartile"].astype(np.int64))
    return RunData(name, _finish(reports), equity,
                   dict(zip(est["nta_code"], est["p_report"], strict=True)), start_ms, end_ms, truth)
