"""Per-cycle inspector dispatch: FCFS baseline and fairness-constrained LPs (PuLP).

Input is a ``dispatch-requests`` message (dict, snake_case as in docs/schemas.md); output is an
``assignments`` message. The full formulation is in ``docs/formulation.md``. In short, for NTAs
i with open reported incidents o_i, estimated hidden incidents h_i (0 for raw demand), urgency
weight w_i, and capacity M = K * C inspections:

    max   sum_i w_i (x_i + eta * y_i)                 expected problems resolved, wait-weighted
    s.t.  sum_i (x_i + y_i) <= M                      capacity
          0 <= x_i <= o_i,  0 <= y_i <= h_i           reactive / proactive inspections
    fair_lp:   (1 + eps) * S_q * D_r >= S_r * D_q     for all quartile pairs (q, r)
    maxmin_lp: maximise min_q S_q / D_q, then efficiency at that level

with S_q = sum_{i in q} (x_i + eta * y_i) and D_q = sum_{i in q} (o_i + h_i). By Little's law the
expected wait of quartile q is proportional to D_q / S_q, so the pair constraints bound the
worst-to-best expected-wait ratio by 1 + eps. The LP relaxation is rounded to integers with a
largest-remainder rule.
"""

from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass, field
from itertools import permutations
from typing import Any, Literal

import pulp

from common.config import load_config

Policy = Literal["fcfs", "efficiency_lp", "fair_lp", "maxmin_lp"]
DemandSource = Literal["raw", "corrected"]


@dataclass(frozen=True)
class DispatchParams:
    policy: Policy
    demand_source: DemandSource
    epsilon: float | None
    capacity: int
    wait_weight_power: float = 1.0
    proactive_hit_rate: float = 0.5
    solver_time_limit_s: float = 10.0

    @staticmethod
    def from_config(cfg: dict[str, Any] | None = None, **overrides: Any) -> DispatchParams:
        d = (cfg or load_config())["dispatch"]
        base: dict[str, Any] = {
            "policy": d["policy"],
            "demand_source": d["demand_source"],
            "epsilon": d["epsilon"],
            "capacity": int(d["inspectors"]) * int(d["capacity_per_inspector"]),
            "wait_weight_power": d["wait_weight_power"],
            "proactive_hit_rate": d["proactive_hit_rate"],
            "solver_time_limit_s": d["solver_time_limit_s"],
        }
        base.update(overrides)
        if base["policy"] not in ("fair_lp",):
            base["epsilon"] = None
        if base["policy"] == "fcfs":  # FCFS has no LP, so no proactive inspections
            base["demand_source"] = "raw"
        return DispatchParams(**base)


@dataclass(frozen=True)
class NtaDemand:
    nta_code: str
    quartile: int | None
    open_incidents: int   # o_i
    hidden: float         # h_i
    weight: float         # w_i

    @property
    def demand(self) -> float:
        return self.open_incidents + self.hidden


@dataclass
class Solution:
    reactive: dict[str, int] = field(default_factory=dict)
    proactive: dict[str, int] = field(default_factory=dict)
    status: str = "ok"
    objective: float | None = None


# --------------------------------------------------------------------------- demand
def build_demand(request: Mapping[str, Any], params: DispatchParams,
                 p_report: Mapping[str, float] | None = None) -> list[NtaDemand]:
    """Turn a dispatch request into per-NTA demand.

    Corrected demand adds h_i = o_i (1 - p_i) / p_i hidden incidents: the unreported
    counterpart of the currently open reported stock, given reporting probability p_i.
    """
    out = []
    for n in request["ntas"]:
        o = int(n["open_incidents"])
        if o <= 0:
            continue
        ages = n.get("open_incident_ages_h") or [n.get("oldest_open_age_h", 0.0)]
        mean_age_days = sum(ages) / len(ages) / 24.0
        hidden = 0.0
        if params.demand_source == "corrected" and p_report is not None:
            p = p_report.get(n["nta_code"])
            if p is not None and 0 < p < 1:
                hidden = o * (1 - p) / p
        q = n.get("income_quartile")
        out.append(NtaDemand(n["nta_code"], int(q) if q is not None else None, o, hidden,
                             (1.0 + mean_age_days) ** params.wait_weight_power))
    return out


# --------------------------------------------------------------------------- FCFS
def solve_fcfs(request: Mapping[str, Any], capacity: int) -> Solution:
    """City-wide oldest-first: serve the ``capacity`` oldest open incidents."""
    ages = [(age, n["nta_code"]) for n in request["ntas"] for age in n.get("open_incident_ages_h", [])]
    ages.sort(key=lambda t: -t[0])
    sol = Solution(status="fcfs")
    for _, nta in ages[:capacity]:
        sol.reactive[nta] = sol.reactive.get(nta, 0) + 1
    return sol


# --------------------------------------------------------------------------- LP
def _solver(params: DispatchParams) -> pulp.LpSolver:
    highs = pulp.HiGHS(msg=False, timeLimit=params.solver_time_limit_s)
    if highs.available():
        return highs
    return pulp.PULP_CBC_CMD(msg=False, timeLimit=params.solver_time_limit_s)


def _quartile_groups(demands: list[NtaDemand]) -> dict[int, list[int]]:
    groups: dict[int, list[int]] = {}
    for idx, d in enumerate(demands):
        if d.quartile is not None and d.demand > 0:
            groups.setdefault(d.quartile, []).append(idx)
    return groups


def solve_lp(demands: list[NtaDemand],
             params: DispatchParams) -> tuple[list[float], list[float], str, float | None]:
    """Solve the LP relaxation; returns fractional (x, y), status and objective."""
    n = len(demands)
    if n == 0:
        return [], [], "empty", 0.0
    eta = params.proactive_hit_rate
    prob = pulp.LpProblem("dispatch", pulp.LpMaximize)
    x = [pulp.LpVariable(f"x{i}", 0, d.open_incidents) for i, d in enumerate(demands)]
    y = [pulp.LpVariable(f"y{i}", 0, d.hidden) for i, d in enumerate(demands)]
    efficiency = pulp.lpSum(d.weight * (x[i] + eta * y[i]) for i, d in enumerate(demands))
    prob += pulp.lpSum(x) + pulp.lpSum(y) <= params.capacity, "capacity"

    groups = _quartile_groups(demands)
    served = {q: pulp.lpSum(x[i] + eta * y[i] for i in idx) for q, idx in groups.items()}
    dem = {q: sum(demands[i].demand for i in idx) for q, idx in groups.items()}

    if params.policy == "fair_lp" and len(groups) > 1:
        eps = params.epsilon or 0.0
        for q, r in permutations(groups, 2):
            prob += (1 + eps) * dem[r] * served[q] >= dem[q] * served[r], f"fair_{q}_{r}"

    if params.policy == "maxmin_lp" and groups:
        t = pulp.LpVariable("t", 0, 1)
        for q in groups:
            prob += served[q] >= t * dem[q], f"maxmin_{q}"
        prob.setObjective(t)
        prob.solve(_solver(params))
        if pulp.LpStatus[prob.status] != "Optimal":
            return [0.0] * n, [0.0] * n, pulp.LpStatus[prob.status], None
        # stage 2: keep every quartile at least at the optimal min service ratio
        t.lowBound = max(0.0, (t.value() or 0.0) - 1e-7)

    prob.setObjective(efficiency)
    prob.solve(_solver(params))
    status = pulp.LpStatus[prob.status]
    if status != "Optimal":
        return [0.0] * n, [0.0] * n, status, None
    xs = [max(0.0, v.value() or 0.0) for v in x]
    ys = [max(0.0, v.value() or 0.0) for v in y]
    return xs, ys, "optimal", float(pulp.value(efficiency))


def round_allocation(values: list[float], upper: list[float], budget: int) -> list[int]:
    """Largest-remainder rounding: integer vector <= upper, sum <= budget, close to values."""
    floors = [min(math.floor(v + 1e-9), math.floor(u + 1e-9)) for v, u in zip(values, upper, strict=True)]
    left = budget - sum(floors)
    if left < 0:  # cannot happen for feasible LP output, but stay safe
        return floors
    order = sorted(range(len(values)), key=lambda i: values[i] - floors[i], reverse=True)
    for i in order:
        if left == 0:
            break
        if values[i] - floors[i] > 1e-6 and floors[i] + 1 <= upper[i] + 1e-9:
            floors[i] += 1
            left -= 1
    return floors


def solve(request: Mapping[str, Any], params: DispatchParams,
          p_report: Mapping[str, float] | None = None) -> Solution:
    if params.policy == "fcfs":
        return solve_fcfs(request, params.capacity)
    demands = build_demand(request, params, p_report)
    xs, ys, status, obj = solve_lp(demands, params)
    rx = round_allocation(xs, [d.open_incidents for d in demands], params.capacity)
    ry = round_allocation(ys, [math.floor(d.hidden) for d in demands], params.capacity - sum(rx))
    sol = Solution(status=status, objective=obj)
    for d, a, b in zip(demands, rx, ry, strict=True):
        if a:
            sol.reactive[d.nta_code] = a
        if b:
            sol.proactive[d.nta_code] = b
    return sol


def dispatch(request: Mapping[str, Any], params: DispatchParams,
             p_report: Mapping[str, float] | None = None) -> dict[str, Any]:
    """Dispatch request (dict) -> assignment message (dict), per docs/schemas.md."""
    sol = solve(request, params, p_report)
    ntas = sorted(set(sol.reactive) | set(sol.proactive))
    return {
        "run_id": request["run_id"],
        "cycle_id": request["cycle_id"],
        "cycle_ts_ms": request["cycle_ts_ms"],
        "policy": params.policy,
        "demand_source": params.demand_source,
        "epsilon": params.epsilon,
        "capacity": params.capacity,
        "solver_status": sol.status,
        "objective": sol.objective,
        "allocations": [{"nta_code": c, "reactive": sol.reactive.get(c, 0), "proactive": sol.proactive.get(c, 0)}
                        for c in ntas],
    }
