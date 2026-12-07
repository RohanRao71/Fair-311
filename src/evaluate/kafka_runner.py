"""Run one policy through the real streaming stack (Kafka + Java + Python service).

Per run: reset the per-run topics, start ``BacklogApp`` with a fresh ``application.id``
(``fair311-backlog-<run_id>``) and wiped local state (``--reset``), start the dispatch service,
replay the season in lockstep, then read ``backlog-log`` and ``assignments`` back into a
:class:`~evaluate.simulator.SimLog` so metrics are computed identically to the in-process backend.

Requires ``make kafka-up`` and ``make java-dist`` (installs the launcher under stream-java/build).
"""

from __future__ import annotations

import functools
import json
import logging
import os
import shutil
import subprocess
import tempfile
import threading
import time
from pathlib import Path

from confluent_kafka import Consumer, TopicPartition

from common import kafka_admin
from common.config import REPO_ROOT, load_config
from evaluate.datasets import RunData
from evaluate.simulator import SimLog
from ingest.export_for_stream import export
from optimize.dispatch_lp import DispatchParams
from optimize.service import DispatchService

log = logging.getLogger(__name__)
_seeded: set[str] = set()


def launcher() -> list[str]:
    name = "fair311-stream.bat" if os.name == "nt" else "fair311-stream"
    path = REPO_ROOT / "stream-java" / "build" / "install" / "fair311-stream" / "bin" / name
    if not path.exists():
        raise FileNotFoundError(f"{path} missing: run `make java-dist` first")
    return [str(path)]


def stop_process(proc: subprocess.Popen[bytes], timeout_s: float = 30) -> None:
    """Stop a launcher process *and its children*.

    On Windows the launcher is a ``.bat`` file: ``terminate()`` would only kill ``cmd.exe`` and
    leave the JVM running, so kill the whole process tree instead.
    """
    if proc.poll() is not None:
        return
    if os.name == "nt":
        subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"], capture_output=True, check=False)
    else:
        proc.terminate()
    try:
        proc.wait(timeout=timeout_s)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait(timeout=timeout_s)


@functools.cache
def java_env() -> dict[str, str]:
    """Environment with JAVA_HOME set to Gradle's Java 21 toolchain (system JDK may be older)."""
    gradlew = REPO_ROOT / "stream-java" / ("gradlew.bat" if os.name == "nt" else "gradlew")
    out = subprocess.run([str(gradlew), "-q", "printJavaHome"], cwd=gradlew.parent, check=True,
                         capture_output=True, text=True).stdout
    return {**os.environ, "JAVA_HOME": out.strip().splitlines()[-1]}


def _drain(topic: str, run_id: str, idle_s: float = 5.0) -> list[dict]:
    cfg = load_config()
    c = Consumer({"bootstrap.servers": cfg["stream"]["bootstrap_servers"], "group.id": f"drain-{time.time_ns()}",
                  "enable.auto.commit": False, "auto.offset.reset": "earliest"})
    c.assign([TopicPartition(topic, 0, 0)])
    out, last = [], time.time()
    while time.time() - last < idle_s:
        msg = c.poll(0.5)
        if msg is None or msg.error() or msg.value() is None:
            continue
        v = json.loads(msg.value())  # type: ignore[arg-type]
        if v.get("run_id") == run_id:
            out.append(v)
        last = time.time()
    c.close()
    return out


def run_policy(run: RunData, params: DispatchParams, run_id: str, timeout_s: int = 3600) -> SimLog:
    cfg = load_config()
    topics = cfg["stream"]["topics"]
    kafka_admin.wait()
    kafka_admin.reset()
    paths = export(run)
    if run.name not in _seeded:
        subprocess.run([*launcher(), "seed", str(paths["equity"])], check=True, env=java_env())
        _seeded.add(run.name)

    state_dir = Path(tempfile.mkdtemp(prefix="fair311-state-"))
    streams = subprocess.Popen([*launcher(), "backlog", "--run-id", run_id, "--reset",
                                "--cycle-hours", str(cfg["stream"]["cycle_hours"]), "--state-dir", str(state_dir)],
                               env=java_env())
    p_report = run.p_report if params.demand_source == "corrected" else None
    service = DispatchService(params, p_report, run_id)
    stop = threading.Event()
    svc_thread = threading.Thread(target=service.run, args=(stop,), daemon=True)
    svc_thread.start()
    try:
        subprocess.run([*launcher(), "replay", str(paths["complaints"]), "--run-id", run_id, "--lockstep",
                        "--speedup", "0", "--cycle-hours", str(cfg["stream"]["cycle_hours"])],
                       check=True, timeout=timeout_s, env=java_env())
        entries = _drain(topics["backlog_log"], run_id)
        assignments = _drain(topics["assignments"], run_id, idle_s=1.0)
    finally:
        stop.set()
        svc_thread.join(timeout=10)
        stop_process(streams)
        shutil.rmtree(state_dir, ignore_errors=True)

    sim_log = SimLog(assignments=sorted(assignments, key=lambda a: a["cycle_id"]))
    for e in entries:
        if e["type"] == "RESOLUTION":
            sim_log.resolutions.append(e)
        else:
            snap = e["snapshot"]
            sim_log.snapshots.append({"cycle_ts_ms": snap["cycle_ts_ms"],
                                      "open": {n["nta_code"]: n["open_incidents"] for n in snap["ntas"]}})
    log.info("kafka run %s: %d snapshots, %d resolutions", run_id, len(sim_log.snapshots),
             len(sim_log.resolutions))
    return sim_log
