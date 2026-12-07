"""Verification: the LP relaxation reaches hand-solved optima (objective and solution)."""

from __future__ import annotations

import pytest

from optimize.dispatch_lp import DispatchParams, NtaDemand, solve_lp


def params(policy: str, eps: float | None = None, cap: int = 10) -> DispatchParams:
    return DispatchParams(policy=policy, demand_source="corrected", epsilon=eps, capacity=cap,  # type: ignore[arg-type]
                          wait_weight_power=1.0, proactive_hit_rate=0.5)


# A: Q1, 10 open, weight 2 (mean age 1 day); B: Q4, 10 open, weight 4 (mean age 3 days)
EQUAL = [NtaDemand("A", 1, 10, 0.0, 2.0), NtaDemand("B", 4, 10, 0.0, 4.0)]


def test_efficiency_optimum() -> None:
    # all 10 inspections to the heavier weight: objective 10 * 4 = 40
    x, y, status, obj = solve_lp(EQUAL, params("efficiency_lp"))
    assert status == "optimal"
    assert x == pytest.approx([0, 10], abs=1e-6)
    assert obj == pytest.approx(40.0)


@pytest.mark.parametrize(("eps", "xa", "obj"), [
    (0.0, 5.0, 30.0),        # S_A = S_B: 5 * 2 + 5 * 4
    (0.5, 4.0, 32.0),        # S_B <= 1.5 S_A, S_A + S_B = 10 -> S_A = 4
    (1.0, 10 / 3, 100 / 3),  # S_B <= 2 S_A -> S_A = 10/3, obj = 2 * 10/3 + 4 * 20/3
])
def test_fair_optimum(eps: float, xa: float, obj: float) -> None:
    x, _, status, o = solve_lp(EQUAL, params("fair_lp", eps))
    assert status == "optimal"
    assert x[0] == pytest.approx(xa, abs=1e-6)
    assert x[0] + x[1] == pytest.approx(10.0, abs=1e-6)
    assert o == pytest.approx(obj, abs=1e-6)


def test_maxmin_optimum_equal_demand() -> None:
    # stage 2 relaxes the optimal min service ratio by 1e-7 (dispatch_lp.solve_lp) for numerical
    # feasibility; with demand 10 per quartile that allows a 1e-6 shift between quartiles
    x, _, _, obj = solve_lp(EQUAL, params("maxmin_lp"))
    assert x == pytest.approx([5, 5], abs=1e-5)
    assert obj == pytest.approx(30.0, abs=1e-5)


def test_fair_corrected_optimum_with_proactive() -> None:
    """Hand-solved: A (Q1) has 2 open + 2 hidden, B (Q4) 2 open; capacity 4, eta 0.5, eps 0.

    Fairness needs S_A / 4 = S_B / 2, i.e. S_A = 2 t, S_B = t. Reactive A costs 1 per unit of
    service up to 2, proactive A costs 2 per unit: cost = t + 2 + 2 (2t - 2) = 5t - 2 <= 4, so
    t = 1.2: x_A = 2, y_A = 0.8, x_B = 1.2 and objective 2 * (2.4 + 1.2) = 7.2.
    """
    d = [NtaDemand("A", 1, 2, 2.0, 2.0), NtaDemand("B", 4, 2, 0.0, 2.0)]
    x, y, status, obj = solve_lp(d, params("fair_lp", 0.0, cap=4))
    assert status == "optimal"
    assert x == pytest.approx([2.0, 1.2], abs=1e-6)
    assert y == pytest.approx([0.8, 0.0], abs=1e-6)
    assert obj == pytest.approx(7.2, abs=1e-6)
    # without the fairness constraint the hidden demand is never worth a proactive inspection
    x, y, _, obj = solve_lp(d, params("efficiency_lp", cap=4))
    assert x == pytest.approx([2.0, 2.0], abs=1e-6) and y == pytest.approx([0, 0], abs=1e-6)
    assert obj == pytest.approx(8.0, abs=1e-6)


def test_empty_request() -> None:
    assert solve_lp([], params("fair_lp", 0.1)) == ([], [], "empty", 0.0)
