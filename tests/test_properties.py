"""Verification: invariants of the optimizer and the closed loop on random inputs (hypothesis).

* capacity is never exceeded; allocations are non-negative and within each NTA's backlog;
* the fair LP relaxation satisfies every quartile-pair constraint;
* the efficiency LP never idles while backlog remains;
* the simulator conserves reports (open + resolved = reported) and never closes more than is open.
"""

from __future__ import annotations

import math
from itertools import permutations

from hypothesis import given, settings
from hypothesis import strategies as st

from evaluate.simulator import simulate
from optimize.dispatch_lp import DispatchParams, build_demand, dispatch, solve, solve_lp

QUARTILES = st.one_of(st.none(), st.integers(1, 4))


@st.composite
def requests(draw: st.DrawFn) -> dict:
    n = draw(st.integers(1, 8))
    ntas = []
    for i in range(n):
        ages = draw(st.lists(st.floats(0, 500, allow_nan=False), min_size=1, max_size=12))
        ntas.append({"nta_code": f"N{i}", "income_quartile": draw(QUARTILES), "renter_households": 1000.0,
                     "open_incidents": len(ages), "open_reports": len(ages), "oldest_open_age_h": max(ages),
                     "open_incident_ages_h": sorted(ages, reverse=True), "arrivals_24h": 0, "arrivals_7d": 0})
    return {"run_id": "p", "cycle_id": 1, "cycle_ts_ms": 0, "ntas": ntas}


def params(policy: str, cap: int, eps: float, demand: str = "corrected") -> DispatchParams:
    return DispatchParams.from_config(policy=policy, demand_source=demand, epsilon=eps, capacity=cap)


POLICIES = st.sampled_from(["fcfs", "efficiency_lp", "fair_lp", "maxmin_lp"])


@settings(max_examples=60, deadline=None)
@given(req=requests(), policy=POLICIES, cap=st.integers(0, 60), eps=st.sampled_from([0.0, 0.1, 0.5]),
       p=st.floats(0.2, 1.0))
def test_allocation_respects_capacity_bounds_and_sign(req: dict, policy: str, cap: int, eps: float,
                                                      p: float) -> None:
    prm = params(policy, cap, eps)
    p_report = {n["nta_code"]: p for n in req["ntas"]}
    sol = solve(req, prm, p_report)
    hidden = {d.nta_code: d.hidden for d in build_demand(req, prm, p_report)}
    open_ = {n["nta_code"]: n["open_incidents"] for n in req["ntas"]}
    assert sum(sol.reactive.values()) + sum(sol.proactive.values()) <= cap
    for code, k in sol.reactive.items():
        assert 0 <= k <= open_[code]
    for code, k in sol.proactive.items():
        assert 0 <= k <= math.floor(hidden.get(code, 0.0) + 1e-9)


@settings(max_examples=60, deadline=None)
@given(req=requests(), cap=st.integers(1, 60), eps=st.sampled_from([0.0, 0.1, 0.25, 0.5]))
def test_fair_lp_relaxation_satisfies_pair_constraints(req: dict, cap: int, eps: float) -> None:
    prm = params("fair_lp", cap, eps, demand="raw")
    demands = build_demand(req, prm)
    x, y, status, _ = solve_lp(demands, prm)
    assert status == "optimal"
    served: dict[int, float] = {}
    dem: dict[int, float] = {}
    for d, xi, yi in zip(demands, x, y, strict=True):
        if d.quartile is not None:
            served[d.quartile] = served.get(d.quartile, 0.0) + xi + prm.proactive_hit_rate * yi
            dem[d.quartile] = dem.get(d.quartile, 0.0) + d.demand
    for q, r in permutations(served, 2):
        assert (1 + eps) * dem[r] * served[q] >= dem[q] * served[r] - 1e-6 * (1 + dem[q] * dem[r])


@settings(max_examples=60, deadline=None)
@given(req=requests(), cap=st.integers(0, 60))
def test_efficiency_lp_is_non_idling(req: dict, cap: int) -> None:
    sol = solve(req, params("efficiency_lp", cap, 0.0, demand="raw"))
    total_open = sum(n["open_incidents"] for n in req["ntas"])
    assert sum(sol.reactive.values()) == min(cap, total_open)


@st.composite
def event_streams(draw: st.DrawFn) -> list[tuple[int, str, str]]:
    n = draw(st.integers(0, 60))
    ts = sorted(draw(st.lists(st.integers(0, 5 * 24 * 3_600_000), min_size=n, max_size=n)))
    return [(t, draw(st.sampled_from(["A", "B", "C"])), draw(st.sampled_from(["b1", "b2", "b3", "b4"])))
            for t in ts]


@settings(max_examples=60, deadline=None)
@given(events=event_streams(), k=st.integers(0, 5), policy=POLICIES)
def test_simulator_conserves_reports(events: list[tuple[int, str, str]], k: int, policy: str) -> None:
    prm = params(policy, k, 0.1, demand="raw")
    log = simulate(events, lambda r: dispatch(r, prm), "p", 4 * 3_600_000,
                   {"A": (1, 1.0), "B": (4, 1.0), "C": (None, None)}, keep_snapshots=True)
    resolved = sum(len(r["report_ts_ms"]) for r in log.resolutions)
    last = log.snapshots[-1] if log.snapshots else {"ntas": []}
    # the final snapshot precedes the final assignment: add what that assignment closed
    final_cycle = log.assignments[-1]["cycle_id"] if log.assignments else None
    closed_last = sum(len(r["report_ts_ms"]) for r in log.resolutions if r["cycle_id"] == final_cycle)
    open_reports = sum(n["open_reports"] for n in last["ntas"]) - closed_last
    assert resolved + open_reports == len(events)
    for a in log.assignments:
        assert sum(al["reactive"] + al["proactive"] for al in a["allocations"]) <= k
    for s in log.snapshots:
        assert all(n["open_incidents"] >= 1 and n["open_reports"] >= n["open_incidents"] for n in s["ntas"])

