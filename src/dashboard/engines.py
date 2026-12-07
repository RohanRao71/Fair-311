"""Replay engines behind the dashboard: offline playback and live Kafka.

Both run in a background thread, append frames to per-side lists and honour pause / resume /
speed. One *side* is one policy; side-by-side mode runs two sides on the same replay.

* :class:`OfflineEngine` plays the precomputed ``results/demo`` traces: no Kafka, no Docker.
* :class:`KafkaEngine` runs the real stack on the demo week: it resets the topics, starts one
  Java ``BacklogApp`` per side, and replays complaints with the Java replayer in lockstep. The
  backend itself is the dispatch service: it consumes ``dispatch-requests``, solves the LP and
  publishes ``assignments``. Holding back an assignment blocks the replayer, which is how pause
  and replay speed work.
"""

from __future__ import annotations

import json
import logging
import shutil
import threading
import time
import uuid
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from dashboard.frames import FrameBuilder

log = logging.getLogger(__name__)
HOUR_MS = 3_600_000


@dataclass
class SessionState:
    mode: str
    dataset: str
    sides: list[str]                   # policy keys, 1 or 2
    speed: float                       # cycles per second
    status: str = "starting"           # starting | warming_up | running | paused | finished | error
    error: str | None = None
    total_cycles: int | None = None
    frames: dict[str, list[dict[str, Any]]] = field(default_factory=dict)

    def public(self) -> dict[str, Any]:
        return {"mode": self.mode, "dataset": self.dataset, "sides": self.sides, "speed": self.speed,
                "status": self.status, "error": self.error, "total_cycles": self.total_cycles,
                "cycles_done": min((len(v) for v in self.frames.values()), default=0)}


class Engine(ABC):
    def __init__(self, state: SessionState) -> None:
        self.state = state
        self.state.frames = {k: [] for k in state.sides}
        self._run = threading.Event()   # set = playing
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._main, daemon=True, name=f"engine-{state.mode}")

    def start(self) -> None:
        self._run.set()
        self._thread.start()

    def pause(self) -> None:
        self._run.clear()
        if self.state.status in ("running", "warming_up"):
            self.state.status = "paused"

    def resume(self) -> None:
        if self.state.status == "paused":
            self.state.status = "running"
        self._run.set()

    def set_speed(self, speed: float) -> None:
        self.state.speed = max(0.1, min(float(speed), 50.0))

    def stop(self) -> None:
        self._stop.set()
        self._run.set()
        self._thread.join(timeout=30)

    def _wait_turn(self) -> bool:
        """Block while paused, then sleep one cycle at the current speed. False when stopping."""
        while not self._run.wait(0.1):
            if self._stop.is_set():
                return False
        if self._stop.is_set():
            return False
        end = time.time() + 1.0 / self.state.speed
        while time.time() < end:
            if self._stop.is_set():
                return False
            time.sleep(min(0.05, max(0.0, end - time.time())))
        return not self._stop.is_set()

    def _main(self) -> None:
        try:
            self.state.status = "running"
            self.run()
            if not self._stop.is_set():
                self.state.status = "finished"
        except Exception as e:  # noqa: BLE001 - surface any failure to the UI
            log.exception("engine failed")
            self.state.status, self.state.error = "error", f"{type(e).__name__}: {e}"

    @abstractmethod
    def run(self) -> None: ...


class OfflineEngine(Engine):
    """Plays precomputed frames (``results/demo/<dataset>/<policy_key>.json``)."""

    def __init__(self, state: SessionState, demo_dir: Path) -> None:
        super().__init__(state)
        self.traces = {k: json.loads((demo_dir / state.dataset / f"{k}.json").read_text(encoding="utf-8"))
                       ["frames"]
                       for k in state.sides}
        self.state.total_cycles = min(len(v) for v in self.traces.values())

    def run(self) -> None:
        for i in range(self.state.total_cycles or 0):
            if not self._wait_turn():
                return
            for k in self.state.sides:
                self.state.frames[k].append(self.traces[k][i])


class KafkaEngine(Engine):
    """Drives the real streaming stack on the demo week (see module docstring)."""

    def __init__(self, state: SessionState) -> None:
        super().__init__(state)
        self.procs: list[Any] = []
        self.state_dirs: list[str] = []

    def run(self) -> None:  # noqa: C901 - linear orchestration, kept in one place on purpose
        import subprocess
        import tempfile

        from confluent_kafka import Consumer, Producer

        from common import kafka_admin
        from common.config import load_config
        from dashboard.traces import baseline_params, lookups
        from evaluate.kafka_runner import java_env, launcher, stop_process
        from evaluate.run_experiments import PolicySpec, capacity, default_setting, demo_data
        from ingest.export_for_stream import export
        from optimize.dispatch_lp import DispatchParams, dispatch

        cfg = load_config()
        topics, servers = cfg["stream"]["topics"], cfg["stream"]["bootstrap_servers"]
        setting = default_setting(cfg)
        run = demo_data(self.state.dataset)
        start_ms, _ = run.metric_bounds
        q, rh, names = lookups(run)
        base = baseline_params(cfg)
        nonce = uuid.uuid4().hex[:6]
        sides: dict[str, dict[str, Any]] = {}
        for key in self.state.sides:
            spec = PolicySpec.parse(key)
            params = DispatchParams.from_config(cfg, policy=spec.policy, demand_source=spec.demand,
                                                epsilon=spec.epsilon, capacity=capacity(cfg, setting))
            sides[f"dash-{nonce}-{spec.key}".replace(".", "p")] = {
                "key": key, "spec": spec, "params": params,
                "p_report": run.p_report if spec.demand == "corrected" else None,
                "builder": FrameBuilder(spec.label, spec.key, cfg["experiments"]["sla_hours"], q, rh, names)}
        self.state.total_cycles = int(cfg["experiments"]["demo"]["days"] * 24 / setting.cycle_hours) + 1

        kafka_admin.wait(timeout_s=10)
        kafka_admin.reset()
        paths = export(run)
        env = java_env()
        subprocess.run([*launcher(), "seed", str(paths["equity"])], check=True, env=env, capture_output=True)
        for run_id in sides:
            state_dir = tempfile.mkdtemp(prefix="fair311-dash-")
            self.state_dirs.append(state_dir)
            self.procs.append(subprocess.Popen(
                [*launcher(), "backlog", "--run-id", run_id, "--reset", "--cycle-hours", str(setting.cycle_hours),
                 "--state-dir", state_dir], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))

        consumer = Consumer({"bootstrap.servers": servers, "group.id": f"fair311-dashboard-{nonce}",
                             "auto.offset.reset": "earliest", "enable.auto.commit": False})
        consumer.subscribe([topics["dispatch_requests"]])
        producer = Producer({"bootstrap.servers": servers, "linger.ms": 0, "message.max.bytes": 10 * 1024 * 1024})
        time.sleep(3)  # let the Streams apps join before the first TICK
        replayer = subprocess.Popen(
            [*launcher(), "replay", str(paths["complaints"]), "--run-id", next(iter(sides)), "--run-ids",
             ",".join(sides), "--lockstep", "--speedup", "0", "--cycle-hours", str(setting.cycle_hours),
             "--lockstep-timeout-s", "86400"], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        streams_apps = list(self.procs)
        self.procs.append(replayer)

        pending: dict[int, dict[str, dict[str, Any]]] = {}  # cycle -> run_id -> request
        self.state.status = "warming_up"
        try:
            while not self._stop.is_set():
                msg = consumer.poll(0.2)
                if msg is None or msg.error() or msg.value() is None:
                    if any(p.poll() is not None for p in streams_apps):
                        # its side would never send another request and the replay would hang
                        raise RuntimeError("a Kafka Streams BacklogApp exited before the replay finished")
                    if replayer.poll() is not None and not pending:
                        break  # replay finished and every request answered
                    continue
                req = json.loads(msg.value())  # type: ignore[arg-type]
                if req.get("run_id") not in sides:
                    continue
                pending.setdefault(req["cycle_id"], {})[req["run_id"]] = req
                cycle = req["cycle_id"]
                if len(pending[cycle]) < len(sides):
                    continue  # answer all sides of a cycle together so they stay in step
                reqs = pending.pop(cycle)
                visible = next(iter(reqs.values()))["cycle_ts_ms"] >= start_ms
                if visible and self.state.status == "warming_up":
                    self.state.status = "running"
                if visible and not self._wait_turn():
                    break  # warm-up cycles run at full speed and are not shown
                for run_id, r in reqs.items():
                    side = sides[run_id]
                    a = dispatch(r, side["params"], side["p_report"])
                    producer.produce(topics["assignments"], key=run_id.encode(), value=json.dumps(a).encode(),
                                     timestamp=int(r["cycle_ts_ms"]))
                    if visible:
                        b = None if side["spec"].family == "efficiency_lp" else dispatch(r, base)
                        self.state.frames[side["key"]].append(side["builder"].add(r, a, b))
                producer.flush()
        finally:
            consumer.close()
            for p in self.procs:
                stop_process(p)
            for d in self.state_dirs:
                shutil.rmtree(d, ignore_errors=True)

    def stop(self) -> None:
        super().stop()
        from evaluate.kafka_runner import stop_process

        for p in self.procs:
            stop_process(p)


def kafka_available(timeout_s: float = 2.0) -> bool:
    """True when a broker answers and the Java launcher is installed."""
    try:
        from confluent_kafka.admin import AdminClient

        from common.config import load_config
        from evaluate.kafka_runner import launcher

        launcher()
        AdminClient({"bootstrap.servers": load_config()["stream"]["bootstrap_servers"],
                     "socket.timeout.ms": int(timeout_s * 1000)}).list_topics(timeout=timeout_s)
        return True
    except Exception:  # noqa: BLE001 - any failure means "not available"
        return False
