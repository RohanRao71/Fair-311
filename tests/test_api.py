"""Verification of the FastAPI dashboard backend (offline mode, with a tiny generated trace set)."""

from __future__ import annotations

import json
import time
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from dashboard.app import create_app
from dashboard.frames import FrameBuilder, coverage_gap, explain, quartile_service

POLICIES = [{"key": "efficiency_lp-raw", "label": "B. Efficiency-only LP"},
            {"key": "fair_lp-corrected-e0.1", "label": "D. Fair LP, corrected demand ε=0.1"}]


def request(cycle: int) -> dict:
    return {"run_id": "t", "cycle_id": cycle, "cycle_ts_ms": cycle * 4 * 3_600_000, "ntas": [
        {"nta_code": "BX0101", "income_quartile": 1, "open_incidents": 4, "open_reports": 4,
         "oldest_open_age_h": 80,
         "open_incident_ages_h": [80.0, 10.0, 5.0, 1.0], "arrivals_24h": 0, "arrivals_7d": 0},
        {"nta_code": "MN0101", "income_quartile": 4, "open_incidents": 2, "open_reports": 2,
         "oldest_open_age_h": 9,
         "open_incident_ages_h": [9.0, 2.0], "arrivals_24h": 0, "arrivals_7d": 0}]}


def assignment(cycle: int, policy: str, bx: int, mn: int) -> dict:
    return {"run_id": "t", "cycle_id": cycle, "cycle_ts_ms": cycle * 4 * 3_600_000, "policy": policy,
            "capacity": 4, "allocations": [{"nta_code": "BX0101", "reactive": bx, "proactive": 0},
                                           {"nta_code": "MN0101", "reactive": mn, "proactive": 0}]}


@pytest.fixture
def demo_dir(tmp_path: Path) -> Path:
    q = {"BX0101": 1, "MN0101": 4}
    rh = {"BX0101": 1000.0, "MN0101": 500.0}
    for ds in ("real", "synthetic"):
        (tmp_path / ds).mkdir()
        for p, (bx, mn) in zip(POLICIES, [(2, 2), (3, 1)], strict=True):
            b = FrameBuilder(p["label"], p["key"], 72, q, rh, {"BX0101": "Mott Haven"})
            base = None if p["key"].startswith("eff") else assignment(0, "efficiency_lp", 2, 2)
            frames = [b.add(request(c), assignment(c, p["key"].split("-")[0], bx, mn), base) for c in range(5)]
            (tmp_path / ds / f"{p['key']}.json").write_text(json.dumps({"frames": frames}), encoding="utf-8")
    (tmp_path / "index.json").write_text(json.dumps({"policies": POLICIES, "epsilons": [0.1]}), encoding="utf-8")
    (tmp_path / "nta.geojson").write_text('{"type": "FeatureCollection", "features": []}', encoding="utf-8")
    return tmp_path


@pytest.fixture
def client(demo_dir: Path) -> TestClient:
    return TestClient(create_app(force_offline=True, demo_dir=demo_dir))


def test_status_and_options(client: TestClient) -> None:
    s = client.get("/api/status").json()
    assert s["kafka_available"] is False and s["offline_available"] is True and s["session"] is None
    assert [p["key"] for p in client.get("/api/options").json()["policies"]] == [p["key"] for p in POLICIES]
    assert client.get("/api/geo").json()["type"] == "FeatureCollection"


def test_session_requires_known_policy_and_no_kafka_when_offline(client: TestClient) -> None:
    assert client.post("/api/session", json={"left": "nope"}).status_code == 422
    assert client.post("/api/session", json={"mode": "kafka"}).status_code == 409
    assert client.post("/api/session/pause").status_code == 409  # no session yet


def test_offline_side_by_side_streams_all_frames(client: TestClient) -> None:
    r = client.post("/api/session", json={"mode": "auto", "dataset": "real", "left": "efficiency_lp-raw",
                                          "right": "fair_lp-corrected-e0.1", "speed": 50})
    assert r.status_code == 200 and r.json()["mode"] == "offline"
    got: dict[str, list[int]] = {}
    with client.websocket_connect("/ws") as ws:
        while sum(len(v) for v in got.values()) < 10:
            m = ws.receive_json()
            if m["type"] == "frame":
                got.setdefault(m["side"], []).append(m["index"])
    assert got == {"efficiency_lp-raw": [0, 1, 2, 3, 4], "fair_lp-corrected-e0.1": [0, 1, 2, 3, 4]}
    deadline = time.time() + 5
    while client.get("/api/status").json()["session"]["status"] != "finished" and time.time() < deadline:
        time.sleep(0.05)
    assert client.get("/api/status").json()["session"]["cycles_done"] == 5


def test_pause_resume_speed_reset(client: TestClient) -> None:
    client.post("/api/session", json={"left": "fair_lp-corrected-e0.1", "speed": 0.5})
    assert client.post("/api/session/pause").json()["status"] == "paused"
    done = client.get("/api/status").json()["session"]["cycles_done"]
    time.sleep(0.4)
    assert client.get("/api/status").json()["session"]["cycles_done"] == done  # paused: no progress
    assert client.post("/api/session/speed", json={"speed": 20}).json()["speed"] == 20
    assert client.post("/api/session/resume").json()["status"] == "running"
    assert client.post("/api/session/speed", json={"speed": 0}).status_code == 422
    r = client.post("/api/session/reset").json()
    assert r["cycles_done"] == 0 and r["sides"] == ["fair_lp-corrected-e0.1"]


def test_results_endpoint_lists_figures(client: TestClient) -> None:
    body = client.get("/api/results").json()
    assert set(body) == {"summary", "main_table", "figures"}
    assert all(f.endswith(".png") for f in body["figures"])


def test_frame_quantities_and_explanation() -> None:
    req, eff, fair = request(1), assignment(1, "efficiency_lp", 2, 2), assignment(1, "fair_lp", 3, 1)
    rows = quartile_service(req, fair, 72)
    assert rows[0]["coverage"] == pytest.approx(3 / 4) and rows[3]["coverage"] == pytest.approx(1 / 2)
    assert rows[0]["over_sla"] == 1  # the 80 h incident
    assert coverage_gap(quartile_service(req, eff, 72)) == pytest.approx(1.0 - 0.5)
    text, moves = explain(req, fair, eff, "D", 72, {"BX0101": 1, "MN0101": 4}, {"BX0101": "Mott Haven"})
    assert "Q1 +1" in text and "Q4 -1" in text and "Mott Haven +1" in text and "0.50 → 0.25" in text
    assert {m["nta_code"]: m["delta"] for m in moves} == {"BX0101": 1, "MN0101": -1}
    b = FrameBuilder("D", "k", 72, {"BX0101": 1, "MN0101": 4}, {"BX0101": 1000.0, "MN0101": None})
    f = b.add(req, fair, eff)
    assert f["quartiles"][0]["cum_served"] == 3 and f["quartiles"][0]["cum_mean_wait_h"] == pytest.approx(95 / 3)
    assert f["ntas"]["BX0101"][4] == pytest.approx(4.0) and f["ntas"]["MN0101"][4] is None
