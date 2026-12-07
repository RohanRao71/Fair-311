"""Turn (dispatch request, assignment) pairs into UI frames with a one-line explanation.

A *frame* is what the dashboard draws for one cycle: per-NTA state for the map, per-quartile
service metrics, and a decision-log entry. Both the offline traces (:mod:`dashboard.traces`) and
the live Kafka engine (:mod:`dashboard.engines`) build frames with :class:`FrameBuilder`, so the
two modes show exactly the same quantities.

**Coverage** of a quartile in a cycle = reactive inspections it received / its open incidents
at the start of the cycle. The **coverage gap** is the best minus the worst quartile coverage:
0 means every quartile had the same share of its backlog served this cycle.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any, TypedDict

QUARTILES = (1, 2, 3, 4)
Message = dict[str, Any]


class Move(TypedDict):
    nta_code: str
    quartile: int | None
    delta: int


def _alloc(assignment: Message | None) -> dict[str, tuple[int, int]]:
    if not assignment:
        return {}
    return {a["nta_code"]: (int(a.get("reactive", 0)), int(a.get("proactive", 0)))
            for a in assignment.get("allocations", [])}


def quartile_service(request: Message, assignment: Message | None, sla_hours: float) -> list[dict[str, Any]]:
    """Per quartile: open backlog, inspections and coverage for one cycle."""
    alloc = _alloc(assignment)
    out = {q: {"q": q, "open": 0, "over_sla": 0, "reactive": 0, "proactive": 0, "age_sum": 0.0}
           for q in QUARTILES}
    for n in request["ntas"]:
        q = n.get("income_quartile")
        if q not in out:
            continue
        s = out[q]
        ages = n.get("open_incident_ages_h") or []
        s["open"] += int(n["open_incidents"])
        s["over_sla"] += sum(1 for a in ages if a > sla_hours)
        s["age_sum"] += sum(ages)
        r, p = alloc.get(n["nta_code"], (0, 0))
        s["reactive"] += r
        s["proactive"] += p
    rows = []
    for q in QUARTILES:
        s = out[q]
        rows.append({"q": q, "open": s["open"], "over_sla": s["over_sla"], "reactive": s["reactive"],
                     "proactive": s["proactive"], "coverage": s["reactive"] / s["open"] if s["open"] else None,
                     "mean_age_h": s["age_sum"] / s["open"] if s["open"] else 0.0})
    return rows


def coverage_gap(rows: list[dict[str, Any]]) -> float | None:
    cov = [r["coverage"] for r in rows if r["coverage"] is not None]
    return max(cov) - min(cov) if len(cov) > 1 else None


def explain(request: Message, assignment: Message, baseline: Message | None, label: str, sla_hours: float,
            quartile_of: Mapping[str, int | None],
            names: Mapping[str, str] | None = None) -> tuple[str, list[Move]]:
    """One-line explanation: what moved where compared with the efficiency-only baseline, and the
    effect on the coverage gap. Returns (text, per-NTA moves)."""
    a, b = _alloc(assignment), _alloc(baseline)
    total = sum(r + p for r, p in a.values())
    proactive = sum(p for _, p in a.values())
    gap = coverage_gap(quartile_service(request, assignment, sla_hours))
    gap_txt = "n/a" if gap is None else f"{gap:.2f}"
    head = f"{total} inspections" + (f" ({proactive} proactive)" if proactive else "")
    is_baseline = assignment.get("policy") == "efficiency_lp" and assignment.get("demand_source") == "raw"
    if baseline is None or is_baseline:
        return f"{label}: {head} to the most urgent backlog; coverage gap {gap_txt}.", []

    moves: list[Move] = []
    for code in set(a) | set(b):
        d = sum(a.get(code, (0, 0))) - sum(b.get(code, (0, 0)))
        if d:
            moves.append({"nta_code": code, "quartile": quartile_of.get(code), "delta": d})
    moves.sort(key=lambda m: (-abs(m["delta"]), m["nta_code"]))
    if not moves:
        return f"{label}: {head}; same as efficiency-only; coverage gap {gap_txt}.", []
    by_q: dict[int, int] = {}
    for m in moves:
        if m["quartile"] is not None:
            by_q[m["quartile"]] = by_q.get(m["quartile"], 0) + m["delta"]
    q_txt = ", ".join(f"Q{q} {d:+d}" for q, d in sorted(by_q.items()) if d)
    names = names or {}
    top = ", ".join(f"{names.get(m['nta_code'], m['nta_code'])} {m['delta']:+d}" for m in moves[:3])
    base_gap = coverage_gap(quartile_service(request, baseline, sla_hours))
    effect = (f"coverage gap {base_gap:.2f} → {gap:.2f}" if gap is not None and base_gap is not None
              else f"coverage gap {gap_txt}")
    return f"{label}: {head}. vs efficiency-only: {q_txt or 'same quartile totals'} ({top}); {effect}.", moves


@dataclass
class FrameBuilder:
    """Accumulates per-quartile totals across cycles and emits one frame per cycle."""

    label: str
    policy_key: str
    sla_hours: float
    quartile_of: Mapping[str, int | None]
    renters: Mapping[str, float | None]
    names: Mapping[str, str] = field(default_factory=dict)
    cum: dict[int, dict[str, float]] = field(default_factory=lambda: {
        q: {"served": 0, "wait_sum": 0.0, "late": 0, "proactive": 0} for q in QUARTILES})

    def add(self, request: Message, assignment: Message, baseline: Message | None) -> dict[str, Any]:
        alloc = _alloc(assignment)
        ntas: dict[str, list[float | None]] = {}
        for n in request["ntas"]:
            code = n["nta_code"]
            ages = n.get("open_incident_ages_h") or []
            r, p = alloc.get(code, (0, 0))
            q = n.get("income_quartile")
            if q in self.cum:  # reactive inspections close the NTA's oldest incidents first
                served = ages[:r]
                c = self.cum[q]
                c["served"] += len(served)
                c["wait_sum"] += sum(served)
                c["late"] += sum(1 for a in served if a > self.sla_hours)
                c["proactive"] += p
            rh = self.renters.get(code) or 0.0
            per_1k = 1000.0 * n["open_incidents"] / rh if rh else None
            ntas[code] = [n["open_incidents"], round(ages[0] if ages else 0.0, 1),
                          sum(1 for a in ages if a > self.sla_hours), r + p,
                          None if per_1k is None else round(per_1k, 2)]
        rows = quartile_service(request, assignment, self.sla_hours)
        for row in rows:
            c = self.cum[row["q"]]
            row["cum_served"] = int(c["served"])
            row["cum_mean_wait_h"] = c["wait_sum"] / c["served"] if c["served"] else None
            row["cum_late_share"] = c["late"] / c["served"] if c["served"] else None
            row["cum_proactive"] = int(c["proactive"])
        text, moves = explain(request, assignment, baseline, self.label, self.sla_hours, self.quartile_of,
                              self.names)
        ts = int(request["cycle_ts_ms"])
        return {
            "cycle_id": request["cycle_id"], "ts_ms": ts,
            "time": datetime.fromtimestamp(ts / 1000, UTC).strftime("%a %d %b %Y %H:%M"),
            "policy_key": self.policy_key, "label": self.label,
            "capacity": assignment.get("capacity"), "solver_status": assignment.get("solver_status"),
            "ntas": ntas, "nta_fields": ["open", "oldest_h", "over_sla", "inspections", "open_per_1k_renters"],
            "quartiles": rows, "coverage_gap": coverage_gap(rows),
            "baseline_coverage_gap": coverage_gap(quartile_service(request, baseline, self.sla_hours))
            if baseline else None,
            "decision": text, "moves": moves[:10],
        }
