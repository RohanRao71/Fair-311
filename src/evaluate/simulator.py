"""In-process mirror of the streaming loop (replayer + BacklogApp + dispatch service).

Semantics match ``stream-java`` in lockstep mode exactly (see the parity tests in
``tests/test_simulator.py`` and ``BacklogAppTest.java``, which share one scenario):

* cycle boundaries at multiples of ``cycle_ms`` from the epoch; a snapshot at boundary b
  contains every report with ts < b and every assignment of earlier cycles;
* an NTA's open incidents are keyed by building (``incident_key``); repeat reports join the
  open incident, a report after its incident was closed opens a new one;
* ``reactive`` inspections close the NTA's oldest open incidents.

Used by the experiment runner when Kafka is not available, and for fast sweeps.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass, field
from typing import Any

HOUR_MS = 3_600_000
DAY_MS = 24 * HOUR_MS
WEEK_MS = 7 * DAY_MS

Message = dict[str, Any]
PolicyFn = Callable[[Message], Message]


@dataclass
class _Nta:
    code: str
    quartile: int | None = None
    renter_households: float | None = None
    open: dict[str, list[int]] = field(default_factory=dict)  # incident_key -> report ts (insertion-ordered)
    arrivals: list[int] = field(default_factory=list)


@dataclass
class SimLog:
    snapshots: list[Message] = field(default_factory=list)
    assignments: list[Message] = field(default_factory=list)
    resolutions: list[Message] = field(default_factory=list)


class BacklogSimulator:
    def __init__(self, run_id: str, cycle_ms: int,
                 equity: Mapping[str, tuple[int | None, float | None]],
                 keep_snapshots: bool = False) -> None:
        self.run_id = run_id
        self.cycle_ms = cycle_ms
        self.equity = equity
        self.keep_snapshots = keep_snapshots
        self.ntas: dict[str, _Nta] = {}
        self.log = SimLog()

    def add_report(self, ts: int, nta_code: str, incident_key: str) -> None:
        s = self.ntas.get(nta_code)
        if s is None:
            s = self.ntas[nta_code] = _Nta(nta_code)
        if nta_code in self.equity:
            s.quartile, s.renter_households = self.equity[nta_code]
        s.open.setdefault(incident_key, []).append(ts)
        s.arrivals.append(ts)

    def snapshot(self, boundary: int) -> Message:
        out = []
        for code in sorted(self.ntas):
            s = self.ntas[code]
            s.arrivals = [t for t in s.arrivals if t > boundary - WEEK_MS]
            if not s.open:
                continue
            ages = sorted((max(0, boundary - r[0]) / HOUR_MS for r in s.open.values()), reverse=True)
            out.append({
                "nta_code": code,
                "income_quartile": s.quartile,
                "renter_households": s.renter_households,
                "open_incidents": len(s.open),
                "open_reports": sum(len(r) for r in s.open.values()),
                "oldest_open_age_h": ages[0],
                "open_incident_ages_h": ages,
                "arrivals_24h": sum(1 for t in s.arrivals if boundary - DAY_MS < t <= boundary),
                "arrivals_7d": sum(1 for t in s.arrivals if t <= boundary),
            })
        return {"run_id": self.run_id, "cycle_id": boundary // self.cycle_ms, "cycle_ts_ms": boundary, "ntas": out}

    def apply(self, assignment: Message) -> None:
        if assignment.get("run_id") != self.run_id:
            return
        for alloc in assignment.get("allocations") or []:
            k = int(alloc.get("reactive", 0))
            s = self.ntas.get(alloc["nta_code"])
            if k <= 0 or s is None:
                continue
            for key in list(s.open)[:k]:
                self.log.resolutions.append({
                    "type": "RESOLUTION", "run_id": self.run_id, "cycle_id": assignment["cycle_id"],
                    "ts_ms": assignment["cycle_ts_ms"], "nta_code": s.code, "incident_key": key,
                    "report_ts_ms": s.open.pop(key),
                })

    def cycle(self, boundary: int, policy: PolicyFn) -> None:
        req = self.snapshot(boundary)
        if self.keep_snapshots:
            self.log.snapshots.append(req)
        else:  # compact: open incidents per NTA only
            self.log.snapshots.append({"cycle_ts_ms": boundary, "open": {n["nta_code"]: n["open_incidents"]
                                                                         for n in req["ntas"]}})
        assignment = policy(req)
        self.log.assignments.append(assignment)
        self.apply(assignment)


def simulate(events: Iterable[tuple[int, str, str]], policy: PolicyFn, run_id: str, cycle_ms: int,
             equity: Mapping[str, tuple[int | None, float | None]], keep_snapshots: bool = False) -> SimLog:
    """Replay ``(ts_ms, nta_code, incident_key)`` events (sorted by ts) through the closed loop."""
    sim = BacklogSimulator(run_id, cycle_ms, equity, keep_snapshots)
    next_boundary: int | None = None
    for ts, nta, key in events:
        if next_boundary is None:
            next_boundary = (ts // cycle_ms) * cycle_ms
        while ts >= next_boundary:
            sim.cycle(next_boundary, policy)
            next_boundary += cycle_ms
        sim.add_report(ts, nta, key)
    if next_boundary is not None:
        sim.cycle(next_boundary, policy)  # final snapshot, as the replayer's last TICK
    return sim.log
