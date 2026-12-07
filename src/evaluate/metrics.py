"""Evaluation metrics for one replayed period under one policy.

Only reports (and, on semi-synthetic data, true incidents) created inside the run's measured
period (:attr:`RunData.metric_bounds`) are counted; the replay around it is warm-up / drain.

Per income quartile:
* report waiting time (hours from report to the inspection that closed its incident; reports
  still open when the replay ends are censored there): mean, median, p90;
* **service failure**: share of reports that waited longer than the SLA (``evaluation.sla_hours``)
  or were never served;
* Gini of NTA mean waits within the quartile; share of inspections going to the quartile;
* semi-synthetic only: share of *true* incidents not inspected before they ended naturally.
  Reported incidents count as resolved if inspected before their end; never-reported incidents
  can only be found by proactive inspections, each of which finds a random active hidden
  incident in its NTA with probability ``proactive_hit_rate``.

Run level: overall values, worst quartile, best-worst gap and ratio, Gini across NTAs,
inspector utilisation and wasted (unproductive) proactive inspections.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd

from evaluate.datasets import RunData
from evaluate.simulator import SimLog

HOUR_MS = 3_600_000
QUARTILES = (1, 2, 3, 4)


@dataclass(frozen=True)
class RunMetrics:
    run: dict[str, Any]        # one row of run-level metrics
    quartile: pd.DataFrame     # one row per income quartile
    nta: pd.DataFrame          # one row per NTA (for maps)


def gini(x: np.ndarray) -> float:
    x = np.sort(np.asarray(x, dtype=float))
    x = x[np.isfinite(x)]
    if len(x) == 0 or x.sum() == 0:
        return 0.0
    n = len(x)
    return float((2 * np.arange(1, n + 1) - n - 1).dot(x) / (n * x.sum()))


def report_waits(run: RunData, log: SimLog, measured_only: bool = True) -> pd.DataFrame:
    """One row per report with ``resolved_ms``, ``wait_h`` and ``resolved``."""
    rows = [(r["incident_key"], ts, r["ts_ms"]) for r in log.resolutions for ts in r["report_ts_ms"]]
    res = pd.DataFrame(rows, columns=["incident_key", "ts_ms", "resolved_ms"])
    rep = run.reports[["ts_ms", "nta_code", "incident_key", "income_quartile"]].copy()
    rep["_n"] = rep.groupby(["incident_key", "ts_ms"]).cumcount()
    res["_n"] = res.groupby(["incident_key", "ts_ms"]).cumcount()
    out = rep.merge(res, on=["incident_key", "ts_ms", "_n"], how="left").drop(columns="_n")
    out["resolved"] = out["resolved_ms"].notna()
    end = max(run.season_end_ms, int(out["ts_ms"].max()) if len(out) else run.season_end_ms)
    out["wait_h"] = (out["resolved_ms"].fillna(end) - out["ts_ms"]) / HOUR_MS
    if measured_only:
        lo, hi = run.metric_bounds
        out = out[(out["ts_ms"] >= lo) & (out["ts_ms"] < hi)].reset_index(drop=True)
    return out


def true_resolution(run: RunData, log: SimLog, hit_rate: float, seed: int) -> pd.DataFrame:
    """Per true incident (onset in the measured period): resolved in time, reactively or proactively."""
    assert run.truth is not None
    truth = run.truth[["incident_key", "nta_code", "income_quartile", "onset_ms", "end_ms", "n_reports"]].copy()
    first_res = pd.DataFrame([(r["incident_key"], r["ts_ms"]) for r in log.resolutions],
                             columns=["incident_key", "res_ms"]).groupby("incident_key")["res_ms"].min()
    truth["res_ms"] = truth["incident_key"].map(first_res)
    truth["resolved"] = truth["res_ms"].notna() & (truth["res_ms"] <= truth["end_ms"])

    reported_keys = set(run.reports["incident_key"])
    hidden = truth[~truth["incident_key"].isin(reported_keys)]
    by_nta = {c: (g.index.to_numpy(), g["onset_ms"].to_numpy(), g["end_ms"].to_numpy())
              for c, g in hidden.groupby("nta_code")}
    found = np.zeros(len(truth), dtype=bool)
    rng = np.random.default_rng(seed)
    for a in log.assignments:
        b = a["cycle_ts_ms"]
        for alloc in a.get("allocations", []):
            y = int(alloc.get("proactive", 0))
            if y <= 0 or alloc["nta_code"] not in by_nta:
                continue
            idx, on, en = by_nta[alloc["nta_code"]]
            cand = idx[(on <= b) & (b < en) & ~found[idx]]
            hits = min(int(rng.binomial(y, hit_rate)), len(cand))
            if hits:
                found[rng.choice(cand, size=hits, replace=False)] = True
    truth["proactive_found"] = found
    truth["resolved"] |= found
    lo, hi = run.metric_bounds
    return truth[(truth["onset_ms"] >= lo) & (truth["onset_ms"] < hi)].reset_index(drop=True)


def _spread(s: pd.Series, prefix: str, row: dict[str, Any], higher_is_worse: bool = True) -> None:
    """Worst quartile value, best-worst gap and worst/best ratio of a per-quartile series."""
    s = s.dropna()
    if s.empty:
        return
    worst, best = (s.max(), s.min()) if higher_is_worse else (s.min(), s.max())
    row[f"{prefix}_worst_q"] = float(worst)
    row[f"{prefix}_gap"] = float(abs(worst - best))
    row[f"{prefix}_ratio"] = float(worst / best) if best else np.nan


def compute(run: RunData, log: SimLog, capacity: int, hit_rate: float, seed: int = 0,
            sla_hours: float = 72.0) -> RunMetrics:
    w = report_waits(run, log)
    w["failed"] = (w["wait_h"] > sla_hours) | ~w["resolved"]  # never served counts as a failure
    wq = w[w["income_quartile"].notna()].astype({"income_quartile": int})
    g = wq.groupby("income_quartile")
    nta_wait = wq.groupby(["income_quartile", "nta_code"])["wait_h"].mean()

    q2nta = run.equity.dropna(subset=["income_quartile"]).set_index("nta_code")["income_quartile"].astype(int)
    reactive_nta = pd.Series([r["nta_code"] for r in log.resolutions], dtype=object).value_counts()
    proactive = [(al["nta_code"], int(al.get("proactive", 0))) for a in log.assignments
                 for al in a.get("allocations", []) if al.get("proactive", 0)]
    pro_nta = (pd.DataFrame(proactive, columns=["nta_code", "n"]).groupby("nta_code")["n"].sum()
               if proactive else pd.Series(dtype=float))
    insp_nta = reactive_nta.add(pro_nta, fill_value=0)
    insp_q = insp_nta.groupby(insp_nta.index.map(q2nta)).sum().reindex(QUARTILES).fillna(0)
    pro_q = pro_nta.groupby(pro_nta.index.map(q2nta)).sum().reindex(QUARTILES).fillna(0)

    per_q = pd.DataFrame({
        "reports": g.size(),
        "mean_wait_h": g["wait_h"].mean(),
        "median_wait_h": g["wait_h"].median(),
        "p90_wait_h": g["wait_h"].quantile(0.9),
        "sla_fail_share": g["failed"].mean(),
        "unresolved_report_share": 1 - g["resolved"].mean(),
        "gini_nta_wait": nta_wait.groupby(level=0).apply(lambda s: gini(s.to_numpy())),
        "inspection_share": insp_q / insp_q.sum() if insp_q.sum() else insp_q,
        "proactive_inspections": pro_q,
    }).reindex(QUARTILES)
    per_q.index.name = "income_quartile"

    n_cycles = len(log.assignments)
    n_proactive = int(sum(n for _, n in proactive))
    row: dict[str, Any] = {
        "reports": len(w),
        "mean_wait_h": w["wait_h"].mean(),
        "median_wait_h": w["wait_h"].median(),
        "p90_wait_h": w["wait_h"].quantile(0.9),
        "sla_fail_share": w["failed"].mean(),
        "unresolved_report_share": 1 - w["resolved"].mean(),
        "gini_nta_wait": gini(nta_wait.to_numpy()),
        "utilisation": (len(log.resolutions) + n_proactive) / (capacity * n_cycles) if n_cycles else np.nan,
        "reactive_inspections": len(log.resolutions),
        "proactive_inspections": n_proactive,
        "cycles": n_cycles,
    }
    _spread(per_q["mean_wait_h"], "mean_wait_h", row)
    _spread(per_q["sla_fail_share"], "sla_fail_share", row)

    nta = w.groupby("nta_code").agg(reports=("wait_h", "size"), mean_wait_h=("wait_h", "mean"),
                                    sla_fail_share=("failed", "mean"))
    nta["inspections"] = insp_nta.reindex(nta.index).fillna(0)

    if run.truth is not None:
        t = true_resolution(run, log, hit_rate, seed)
        tq = t.groupby("income_quartile")
        per_q["true_incidents"] = tq.size()
        per_q["true_unresolved"] = tq.size() - tq["resolved"].sum()
        per_q["true_unresolved_share"] = 1 - tq["resolved"].mean()
        row["true_incidents"] = len(t)
        row["true_unresolved_share"] = 1 - t["resolved"].mean()
        _spread(per_q["true_unresolved_share"], "true_unresolved_share", row)
        found = int(t["proactive_found"].sum())
        row["proactive_found"] = found
        row["proactive_wasted_share"] = 1 - found / n_proactive if n_proactive else 0.0
        tn = t.groupby("nta_code").agg(true_incidents=("resolved", "size"), true_resolved=("resolved", "mean"))
        nta = nta.join(tn, how="outer")
        nta["true_unresolved_share"] = 1 - nta.pop("true_resolved")
    return RunMetrics(row, per_q.reset_index(), nta.reset_index())


def failure_series(run: RunData, log: SimLog, sla_hours: float) -> pd.DataFrame:
    """Per cycle boundary and quartile: open reports and open reports already past the SLA.

    A report is open at boundary b if it was created before b and not resolved before b.
    """
    w = report_waits(run, log, measured_only=False)
    w = w[w["income_quartile"].notna()]
    ts = w["ts_ms"].to_numpy()
    res = w["resolved_ms"].fillna(np.inf).to_numpy()
    q = w["income_quartile"].astype(int).to_numpy()
    rows = []
    sla_ms = sla_hours * HOUR_MS
    for b in sorted({a["cycle_ts_ms"] for a in log.assignments}):
        open_ = (ts < b) & (res > b)
        late = open_ & (b - ts > sla_ms)
        for k in QUARTILES:
            m = q == k
            rows.append({"cycle_ts_ms": b, "income_quartile": k, "open_reports": int((open_ & m).sum()),
                         "over_sla_reports": int((late & m).sum())})
    return pd.DataFrame(rows)
