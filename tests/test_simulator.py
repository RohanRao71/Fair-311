"""Parity with stream-java BacklogAppTest: same scenario, same expected values."""

from __future__ import annotations

from evaluate.simulator import BacklogSimulator, simulate

H = 3_600_000
T0 = 1_704_067_200_000
CYCLE = 4 * H
EQUITY = {"BX0101": (1, 1000.0), "MN0101": (4, 2000.0)}


def first_cycle(sim: BacklogSimulator) -> list[dict]:
    reqs = [sim.snapshot(T0)]
    sim.add_report(T0 + H, "BX0101", "A")
    sim.add_report(T0 + 2 * H, "BX0101", "A")
    sim.add_report(T0 + 3 * H, "BX0101", "B")
    sim.add_report(T0 + 3 * H + H // 2, "MN0101", "C")
    reqs.append(sim.snapshot(T0 + CYCLE))
    return reqs


def nta(req: dict, code: str) -> dict:
    return next(n for n in req["ntas"] if n["nta_code"] == code)


def assignment(nta_code: str, reactive: int, run_id: str = "test-run") -> dict:
    return {"run_id": run_id, "cycle_id": (T0 + CYCLE) // CYCLE, "cycle_ts_ms": T0 + CYCLE,
            "allocations": [{"nta_code": nta_code, "reactive": reactive, "proactive": 0}]}


def test_snapshot_matches_java() -> None:
    reqs = first_cycle(BacklogSimulator("test-run", CYCLE, EQUITY))
    assert reqs[0]["ntas"] == [] and reqs[0]["cycle_id"] == T0 // CYCLE
    bx = nta(reqs[1], "BX0101")
    assert (bx["open_incidents"], bx["open_reports"]) == (2, 3)
    assert bx["open_incident_ages_h"] == [3.0, 1.0] and bx["oldest_open_age_h"] == 3.0
    assert (bx["arrivals_24h"], bx["arrivals_7d"]) == (3, 3)
    assert (bx["income_quartile"], bx["renter_households"]) == (1, 1000.0)
    assert nta(reqs[1], "MN0101")["open_incident_ages_h"] == [0.5]


def test_assignment_matches_java() -> None:
    sim = BacklogSimulator("test-run", CYCLE, EQUITY)
    first_cycle(sim)
    sim.apply(assignment("BX0101", 1))
    sim.add_report(T0 + 5 * H, "BX0101", "A")
    req = sim.snapshot(T0 + 2 * CYCLE)
    assert len(sim.log.resolutions) == 1
    res = sim.log.resolutions[0]
    assert res["incident_key"] == "A" and res["report_ts_ms"] == [T0 + H, T0 + 2 * H]
    bx = nta(req, "BX0101")
    assert bx["open_incident_ages_h"] == [5.0, 3.0] and bx["arrivals_24h"] == 4


def test_other_runs_ignored_and_pruning_matches_java() -> None:
    sim = BacklogSimulator("test-run", CYCLE, EQUITY)
    first_cycle(sim)
    sim.apply(assignment("BX0101", 5, run_id="other"))
    assert sim.log.resolutions == []
    sim2 = BacklogSimulator("test-run", CYCLE, EQUITY)
    sim2.add_report(T0 + H, "XX9999", "Z")
    x = nta(sim2.snapshot(T0 + 8 * 24 * H), "XX9999")
    assert x["income_quartile"] is None and x["arrivals_7d"] == 0 and x["oldest_open_age_h"] == 8 * 24 - 1.0


def test_simulate_closed_loop_ticks_and_feedback() -> None:
    events = [(T0 + H, "BX0101", "A"), (T0 + 2 * H, "BX0101", "A"), (T0 + 5 * H, "BX0101", "B")]
    seen: list[dict] = []

    def policy(req: dict) -> dict:
        seen.append(req)
        allocs = [{"nta_code": n["nta_code"], "reactive": 1, "proactive": 0} for n in req["ntas"]]
        return {"run_id": req["run_id"], "cycle_id": req["cycle_id"], "cycle_ts_ms": req["cycle_ts_ms"],
                "allocations": allocs}

    log = simulate(events, policy, "r", CYCLE, EQUITY)
    assert [r["cycle_ts_ms"] for r in seen] == [T0, T0 + CYCLE, T0 + 2 * CYCLE]
    assert [r["incident_key"] for r in log.resolutions] == ["A", "B"]
    assert log.resolutions[0]["ts_ms"] == T0 + CYCLE
