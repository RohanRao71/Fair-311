"""Toy cases for the dispatch policies (hand-computable optima)."""

from __future__ import annotations

import pytest

from optimize.dispatch_lp import DispatchParams, dispatch, round_allocation, solve


def nta(code: str, q: int | None, ages: list[float]) -> dict:
    return {"nta_code": code, "income_quartile": q, "renter_households": 1000.0,
            "open_incidents": len(ages), "open_reports": len(ages),
            "oldest_open_age_h": max(ages), "open_incident_ages_h": sorted(ages, reverse=True),
            "arrivals_24h": 0, "arrivals_7d": 0}


def request(*ntas: dict) -> dict:
    return {"run_id": "t", "cycle_id": 1, "cycle_ts_ms": 0, "ntas": list(ntas)}


# A: Q1, 10 incidents aged 24h (weight 2); B: Q4, 10 incidents aged 72h (weight 4)
REQ = request(nta("A", 1, [24.0] * 10), nta("B", 4, [72.0] * 10))


def params(policy: str, eps: float | None = None, cap: int = 10, demand: str = "raw") -> DispatchParams:
    return DispatchParams(policy=policy, demand_source=demand, epsilon=eps, capacity=cap,  # type: ignore[arg-type]
                          wait_weight_power=1.0, proactive_hit_rate=0.5)


def test_efficiency_lp_serves_highest_weight_first() -> None:
    sol = solve(REQ, params("efficiency_lp"))
    assert sol.reactive == {"B": 10}


@pytest.mark.parametrize(("eps", "expected"), [(0.0, {"A": 5, "B": 5}), (0.5, {"A": 4, "B": 6}),
                                               (1.0, {"A": 4, "B": 6}), (10.0, {"A": 1, "B": 9})])
def test_fair_lp_bounds_service_ratio(eps: float, expected: dict[str, int]) -> None:
    # S_B / S_A <= 1 + eps with equal demand; eps = 1.0 gives fractional 3.33/6.67 -> rounded
    sol = solve(REQ, params("fair_lp", eps))
    if eps == 1.0:
        assert sum(sol.reactive.values()) == 10
        assert sol.reactive["B"] <= 2 * sol.reactive["A"] + 1
    else:
        assert sol.reactive == expected


def test_maxmin_equalises_then_maximises_efficiency() -> None:
    sol = solve(REQ, params("maxmin_lp"))
    assert sol.reactive == {"A": 5, "B": 5}
    # stage 2 chooses *within* a quartile: Q1 must get 5 inspections, all go to the older NTA
    req = request(nta("A1", 1, [24.0] * 5), nta("A2", 1, [120.0] * 5), nta("B", 4, [72.0] * 10))
    sol = solve(req, params("maxmin_lp", cap=10))
    assert sol.reactive == {"A2": 5, "B": 5}


def test_capacity_above_demand_serves_everyone() -> None:
    sol = solve(REQ, params("fair_lp", 0.0, cap=50))
    assert sol.reactive == {"A": 10, "B": 10}


def test_corrected_demand_shifts_service_to_underreporting_nta() -> None:
    # p_A = 0.5 -> hidden_A = 10, D_A = 20, D_B = 10: eps = 0 requires S_A = 2 S_B
    sol = solve(REQ, params("fair_lp", 0.0, demand="corrected"), p_report={"A": 0.5, "B": 1.0})
    assert sol.reactive == {"A": 7, "B": 3}
    assert sol.proactive == {}


def test_proactive_inspections_used_when_reported_backlog_is_exhausted() -> None:
    req = request(nta("A", 1, [24.0] * 2), nta("B", 4, [72.0] * 2))
    sol = solve(req, params("efficiency_lp", cap=10, demand="corrected"))  # no p_report: nothing hidden
    assert sol.proactive == {}
    # ablation policy E: efficiency LP on corrected demand also searches for hidden incidents
    sol = solve(req, params("efficiency_lp", cap=10, demand="corrected"), p_report={"A": 0.25, "B": 1.0})
    assert sol.reactive == {"A": 2, "B": 2} and sol.proactive.get("A", 0) == 6
    p = DispatchParams(policy="fair_lp", demand_source="corrected", epsilon=0.5, capacity=10,
                       proactive_hit_rate=0.5)
    sol = solve(req, p, p_report={"A": 0.25, "B": 1.0})  # hidden_A = 6
    assert sol.reactive == {"A": 2, "B": 2}
    assert sol.proactive.get("A", 0) == 6


def test_fcfs_serves_oldest_incidents_citywide() -> None:
    req = request(nta("A", 1, [100.0, 5.0]), nta("B", 4, [50.0, 40.0, 1.0]))
    sol = solve(req, params("fcfs", cap=3))
    assert sol.reactive == {"A": 1, "B": 2}


def test_unquartiled_ntas_are_served_but_not_constrained() -> None:
    req = request(nta("A", 1, [24.0] * 10), nta("X", None, [500.0] * 3))
    sol = solve(req, params("fair_lp", 0.0, cap=5))
    assert sol.reactive["X"] == 3


def test_round_allocation_respects_budget_and_bounds() -> None:
    assert round_allocation([2.5, 2.5, 4.9], [3, 3, 4], 9) == [3, 2, 4]
    assert sum(round_allocation([0.4] * 10, [1] * 10, 3)) == 3


def test_dispatch_message_shape() -> None:
    msg = dispatch(REQ, params("fair_lp", 0.0))
    assert {"run_id", "cycle_id", "cycle_ts_ms", "policy", "allocations", "capacity"} <= msg.keys()
    assert msg["allocations"] == [{"nta_code": "A", "reactive": 5, "proactive": 0},
                                  {"nta_code": "B", "reactive": 5, "proactive": 0}]
    empty = dispatch(request(), params("fair_lp", 0.0))
    assert empty["allocations"] == []
