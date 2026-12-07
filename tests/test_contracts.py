"""JSON contract tests for every Kafka topic against the shared schemas in ``schemas/``.

The Java side runs the same checks (``SchemaContractTest``, ``BacklogTopologyTest``); the
``PY_*`` / ``JAVA_*`` fixtures here are byte-identical to the Java test fixtures.
"""

from __future__ import annotations

import copy
import json
from pathlib import Path

import jsonschema
import pandas as pd
import pytest

from common.config import REPO_ROOT
from evaluate.simulator import BacklogSimulator
from ingest.export_for_stream import write_equity
from optimize.dispatch_lp import DispatchParams, dispatch

SCHEMAS = REPO_ROOT / "schemas"
TOPICS = ["complaint-event", "nta-equity", "dispatch-request", "assignment", "backlog-log"]

# messages as the Java side writes them (Jackson, snake_case, nulls omitted)
JAVA_TICK = '{"event_type":"TICK","ts_ms":100}'
JAVA_RESOLUTION = ('{"type":"RESOLUTION","run_id":"r1","cycle_id":7,"ts_ms":100,"nta_code":"BX0101",'
                   '"incident_key":"A","report_ts_ms":[1,2]}')
JAVA_REQUEST = ('{"run_id":"r1","cycle_id":7,"cycle_ts_ms":100,"ntas":[{"nta_code":"BX0101","income_quartile":1,'
                '"renter_households":1000.0,"open_incidents":2,"open_reports":3,"oldest_open_age_h":3.0,'
                '"open_incident_ages_h":[3.0,1.0],"arrivals_24h":3,"arrivals_7d":3}]}')


def schema(name: str) -> dict:
    return json.loads((SCHEMAS / f"{name}.schema.json").read_text(encoding="utf-8"))


def validate(name: str, message: dict | str) -> None:
    msg = json.loads(message) if isinstance(message, str) else json.loads(json.dumps(message))
    jsonschema.Draft202012Validator(schema(name)).validate(msg)


@pytest.mark.parametrize("name", TOPICS)
def test_schemas_are_valid_draft_2020_12(name: str) -> None:
    jsonschema.Draft202012Validator.check_schema(schema(name))


def test_backlog_log_embeds_dispatch_request_schema() -> None:
    dr = {k: v for k, v in schema("dispatch-request").items() if not k.startswith("$")}
    assert schema("backlog-log")["$defs"]["DispatchRequest"] == dr


def test_python_complaint_export_matches_schema(tmp_path: Path) -> None:
    from evaluate.datasets import RunData
    from ingest.export_for_stream import write_complaints

    reports = pd.DataFrame({"ts_ms": [1727743495000], "nta_code": ["MN1002"], "incident_key": ["1019400003"],
                            "income_quartile": [4], "unique_key": [62626908]})
    run = RunData("t", reports, pd.DataFrame(), {}, 0, 1)
    path = tmp_path / "c.jsonl"
    write_complaints(run, path)
    for line in path.read_text(encoding="utf-8").splitlines():
        validate("complaint-event", line)


def test_python_equity_export_matches_schema(tmp_path: Path) -> None:
    eq = pd.DataFrame({"nta_code": ["BK0101", "BK5591"], "nta_name": ["Greenpoint", "Park"],
                       "borough": ["Brooklyn"] * 2, "households": [19771.0, 0.0],
                       "renter_households": [16214.0, 0.0], "median_income": [129172.29, None],
                       "income_quartile": [4, None]})
    path = tmp_path / "e.jsonl"
    write_equity(eq, path)
    lines = path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 2
    for line in lines:
        validate("nta-equity", line)


@pytest.mark.parametrize("policy", ["fcfs", "efficiency_lp", "fair_lp", "maxmin_lp"])
@pytest.mark.parametrize("demand", ["raw", "corrected"])
def test_python_assignment_matches_schema(policy: str, demand: str) -> None:
    p = DispatchParams.from_config(policy=policy, demand_source=demand, epsilon=0.1, capacity=3)
    a = dispatch(json.loads(JAVA_REQUEST), p, {"BX0101": 0.5})
    validate("assignment", a)


def test_simulator_messages_match_java_schemas() -> None:
    sim = BacklogSimulator("r1", 4 * 3_600_000, {"BX0101": (1, 1000.0)})
    sim.add_report(1, "BX0101", "A")
    sim.add_report(2, "BX0101", "A")
    sim.add_report(3, "XX9999", "B")
    req = sim.snapshot(4 * 3_600_000)
    validate("dispatch-request", req)
    validate("backlog-log", {"type": "SNAPSHOT", "run_id": "r1", "cycle_id": req["cycle_id"],
                             "ts_ms": req["cycle_ts_ms"], "snapshot": req})
    sim.apply({"run_id": "r1", "cycle_id": 1, "cycle_ts_ms": 4 * 3_600_000,
               "allocations": [{"nta_code": "BX0101", "reactive": 1, "proactive": 0}]})
    res = {k: v for k, v in sim.log.resolutions[0].items()}
    res["report_ts_ms"] = list(res["report_ts_ms"])
    validate("backlog-log", {k: v for k, v in res.items() if k != "type"} | {"type": "RESOLUTION"})


@pytest.mark.parametrize(("name", "message"), [("complaint-event", JAVA_TICK), ("backlog-log", JAVA_RESOLUTION),
                                               ("dispatch-request", JAVA_REQUEST)])
def test_java_written_messages_match_schema(name: str, message: str) -> None:
    validate(name, message)


@pytest.mark.parametrize(("name", "message", "mutate"), [
    ("complaint-event", '{"event_type": "REPORT", "ts_ms": 1}', None),
    ("assignment", None, lambda a: a["allocations"][0].__setitem__("reactive", -1)),
    ("assignment", None, lambda a: a.__setitem__("policy", "random")),
    ("dispatch-request", JAVA_REQUEST, lambda r: r["ntas"][0].pop("open_incidents")),
])
def test_schemas_reject_contract_violations(name: str, message: str | None, mutate) -> None:  # type: ignore[no-untyped-def]
    if message is None:
        p = DispatchParams.from_config(policy="fair_lp", demand_source="raw", epsilon=0.1, capacity=3)
        msg = dispatch(json.loads(JAVA_REQUEST), p)
    else:
        msg = json.loads(message)
    msg = copy.deepcopy(msg)
    if mutate:
        mutate(msg)
    with pytest.raises(jsonschema.ValidationError):
        validate(name, msg)
