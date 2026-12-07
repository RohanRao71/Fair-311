"""Integration: a short replay through the real stack (Docker Kafka + Java BacklogApp + Python service).

Skipped unless a broker answers on ``stream.bootstrap_servers`` and the Java launcher is built
(``docker compose up -d kafka`` and ``make java-dist``). Run only these with ``pytest -m kafka``.
"""

from __future__ import annotations

import pytest

from dashboard.engines import kafka_available

pytestmark = [pytest.mark.kafka, pytest.mark.data, pytest.mark.slow,
              pytest.mark.skipif(not kafka_available(), reason="Kafka broker or Java launcher not available")]


def test_short_replay_through_kafka_matches_in_process_simulator() -> None:
    from common.config import load_config
    from evaluate import datasets
    from evaluate.kafka_runner import run_policy
    from evaluate.metrics import compute
    from evaluate.run_experiments import PolicySpec, default_setting, replay

    cfg = load_config()
    base = datasets.real(cfg)
    start = base.season_start_ms + 100 * 86_400_000
    run = datasets.window(base, start, start + 2 * 86_400_000, warmup_ms=86_400_000, name="it-kafka")
    spec = PolicySpec("fair_lp", "corrected", 0.1)
    expected, params = replay(run, spec, default_setting(cfg))

    got = run_policy(run, params, spec.run_id(run.name), timeout_s=600)

    assert len(got.assignments) == len(expected.assignments) > 0
    assert len(got.snapshots) == len(expected.snapshots)
    key = lambda rs: sorted((r["nta_code"], r["incident_key"], r["ts_ms"]) for r in rs)  # noqa: E731
    assert key(got.resolutions) == key(expected.resolutions)
    m = compute(run, got, params.capacity, cfg["dispatch"]["proactive_hit_rate"])
    assert m.run["reports"] > 0 and 0 < m.run["utilisation"] <= 1
