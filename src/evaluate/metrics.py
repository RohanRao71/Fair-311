"""Evaluation metrics for one replayed season under one policy.

Per income quartile:
* report waiting time (hours from report to the inspection that closed its incident;
  reports still open at season end are censored at season end): mean, median, p90;
* share of reports unresolved at season end;
* Gini of NTA mean waits within the quartile;
* share of inspections (reactive + proactive) going to the quartile;
* semi-synthetic only: share of *true* incidents not inspected before they ended naturally.
  Reported incidents count as resolved if inspected before their end; never-reported incidents
  can only be found by proactive inspections, each of which finds a random active hidden
  incident in its NTA with probability ``proactive_hit_rate``.

Run level: overall wait, worst/best quartile mean-wait ratio, Gini across all NTAs,
inspector utilisation.
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from evaluate.datasets import RunData
from evaluate.simulator import SimLog

HOUR_MS = 3_600_000


def gini(x: np.ndarray) -> float:
    x = np.sort(np.asarray(x, dtype=float))
    x = x[np.isfinite(x)]
    if len(x) == 0 or x.sum() == 0:
        return 0.0
    n = len(x)
    return float((2 * np.arange(1, n + 1) - n - 1).dot(x) / (n * x.sum()))


def report_waits(run: RunData, log: SimLog) -> pd.DataFrame:
    """One row per report with ``wait_h`` and ``resolved``."""
    rows = [(r["incident_key"], ts, r["ts_ms"]) for r in log.resolutions for ts in r["report_ts_ms"]]
    res = pd.DataFrame(rows, columns=["incident_key", "ts_ms", "resolved_ms"])
    rep = run.reports[["ts_ms", "nta_code", "incident_key", "income_quartile"]].copy()
    rep["_n"] = rep.groupby(["incident_key", "ts_ms"]).cumcount()
    res["_n"] = res.groupby(["incident_key", "ts_ms"]).cumcount()
    out = rep.merge(res, on=["incident_key", "ts_ms", "_n"], how="left").drop(columns="_n")
    out["resolved"] = out["resolved_ms"].notna()
    end = np.maximum(run.season_end_ms, out["ts_ms"].max())
    out["wait_h"] = (out["resolved_ms"].fillna(end) - out["ts_ms"]) / HOUR_MS
    return out


def true_resolution(run: RunData, log: SimLog, hit_rate: float, seed: int) -> pd.DataFrame:
    """Per true incident: resolved in time by a reactive or proactive inspection."""
    assert run.truth is not None
    truth = run.truth[["incident_key", "nta_code", "income_quartile", "onset_ms", "end_ms", "n_reports"]].copy()
    first_res = pd.DataFrame([(r["incident_key"], r["ts_ms"]) for r in log.resolutions],
                             columns=["incident_key", "res_ms"]).groupby("incident_key")["res_ms"].min()
    truth["res_ms"] = truth["incident_key"].map(first_res)
    truth["resolved"] = truth["res_ms"].notna() & (truth["res_ms"] <= truth["end_ms"])
    truth["proactive_found"] = False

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
    return truth


def compute(run: RunData, log: SimLog, capacity: int, hit_rate: float,
            seed: int = 0) -> tuple[pd.DataFrame, dict[str, Any]]:
    w = report_waits(run, log)
    wq = w[w["income_quartile"].notna()].astype({"income_quartile": int})
    g = wq.groupby("income_quartile")
    nta_wait = wq.groupby(["income_quartile", "nta_code"])["wait_h"].mean()

    q2nta = run.equity.dropna(subset=["income_quartile"]).set_index("nta_code")["income_quartile"].astype(int)
    insp = pd.Series(0.0, index=range(1, 5))
    reactive_q = pd.Series([r["nta_code"] for r in log.resolutions]).map(q2nta).value_counts()
    proactive = [(al["nta_code"], int(al.get("proactive", 0))) for a in log.assignments
                 for al in a.get("allocations", []) if al.get("proactive", 0)]
    pro_q = (pd.DataFrame(proactive, columns=["nta_code", "n"]).assign(q=lambda d: d["nta_code"].map(q2nta))
             .groupby("q")["n"].sum() if proactive else pd.Series(dtype=float))
    insp = insp.add(reactive_q, fill_value=0).add(pro_q, fill_value=0)

    per_q = pd.DataFrame({
        "reports": g.size(),
        "mean_wait_h": g["wait_h"].mean(),
        "median_wait_h": g["wait_h"].median(),
        "p90_wait_h": g["wait_h"].quantile(0.9),
        "unresolved_report_share": 1 - g["resolved"].mean(),
        "gini_nta_wait": nta_wait.groupby(level=0).apply(lambda s: gini(s.to_numpy())),
        "inspection_share": insp / insp.sum() if insp.sum() else insp,
        "proactive_inspections": pro_q.reindex(range(1, 5)).fillna(0) if len(pro_q) else 0.0,
    })
    per_q.index.name = "income_quartile"

    n_cycles = len(log.assignments)
    n_proactive = sum(n for _, n in proactive)
    run_row: dict[str, Any] = {
        "reports": len(w),
        "mean_wait_h": w["wait_h"].mean(),
        "median_wait_h": w["wait_h"].median(),
        "p90_wait_h": w["wait_h"].quantile(0.9),
        "wait_ratio_worst_best": per_q["mean_wait_h"].max() / per_q["mean_wait_h"].min(),
        "gini_nta_wait": gini(nta_wait.to_numpy()),
        "utilisation": (len(log.resolutions) + n_proactive) / (capacity * n_cycles) if n_cycles else np.nan,
        "reactive_inspections": len(log.resolutions),
        "proactive_inspections": n_proactive,
    }
    if run.truth is not None:
        t = true_resolution(run, log, hit_rate, seed)
        tq = t.groupby("income_quartile")
        per_q["true_incidents"] = tq.size()
        per_q["true_unresolved"] = tq.size() - tq["resolved"].sum()
        per_q["true_unresolved_share"] = 1 - tq["resolved"].mean()
        run_row["true_unresolved_share"] = 1 - t["resolved"].mean()
        run_row["true_unresolved_share_worst_q"] = per_q["true_unresolved_share"].max()
        run_row["proactive_found"] = int(t["proactive_found"].sum())
    return per_q.reset_index(), run_row
