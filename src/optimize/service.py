"""Dispatch service: consume ``dispatch-requests``, solve, publish ``assignments``.

    uv run python -m optimize.service [--policy fair_lp] [--demand corrected] [--epsilon 0.1]
        [--p-report data/processed/p_report_real.json] [--run-id R]

Defaults come from ``dispatch`` in config.yaml.
"""

from __future__ import annotations

import argparse
import json
import logging
import threading
import uuid
from pathlib import Path
from typing import Any

from confluent_kafka import Consumer, Producer

from common.config import load_config
from optimize.dispatch_lp import DispatchParams, dispatch

log = logging.getLogger(__name__)


class DispatchService:
    def __init__(self, params: DispatchParams, p_report: dict[str, float] | None = None,
                 run_id: str | None = None, bootstrap: str | None = None) -> None:
        cfg = load_config()
        self.params, self.p_report, self.run_id = params, p_report, run_id
        self.topics = cfg["stream"]["topics"]
        servers = bootstrap or cfg["stream"]["bootstrap_servers"]
        self.consumer = Consumer({
            "bootstrap.servers": servers,
            "group.id": f"fair311-dispatch-{run_id or 'any'}-{uuid.uuid4().hex[:8]}",
            "auto.offset.reset": "earliest",
            "enable.auto.commit": True,
        })
        self.producer = Producer({"bootstrap.servers": servers, "linger.ms": 0,
                                  "message.max.bytes": 10 * 1024 * 1024})
        self.handled = 0

    def handle(self, request: dict[str, Any]) -> dict[str, Any] | None:
        if self.run_id is not None and request.get("run_id") != self.run_id:
            return None
        assignment = dispatch(request, self.params, self.p_report)
        self.producer.produce(self.topics["assignments"], key=request["run_id"].encode(),
                              value=json.dumps(assignment).encode(), timestamp=int(request["cycle_ts_ms"]))
        self.producer.flush()
        self.handled += 1
        return assignment

    def run(self, stop: threading.Event | None = None) -> None:
        stop = stop or threading.Event()
        self.consumer.subscribe([self.topics["dispatch_requests"]])
        log.info("dispatch service up: %s", self.params)
        try:
            while not stop.is_set():
                msg = self.consumer.poll(0.2)
                if msg is None:
                    continue
                if msg.error():
                    log.warning("consumer error: %s", msg.error())
                    continue
                value = msg.value()
                if value is not None:
                    self.handle(json.loads(value))
        finally:
            self.consumer.close()
            self.producer.flush()


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--policy", choices=["fcfs", "efficiency_lp", "fair_lp", "maxmin_lp"])
    ap.add_argument("--demand", choices=["raw", "corrected"])
    ap.add_argument("--epsilon", type=float)
    ap.add_argument("--p-report", type=Path, help="JSON {nta_code: p}; required for corrected demand")
    ap.add_argument("--run-id")
    args = ap.parse_args()
    overrides = {k: v for k, v in {"policy": args.policy, "demand_source": args.demand,
                                   "epsilon": args.epsilon}.items() if v is not None}
    params = DispatchParams.from_config(**overrides)
    p_report = json.loads(args.p_report.read_text()) if args.p_report else None
    if params.demand_source == "corrected" and p_report is None:
        ap.error("--p-report is required for corrected demand (see ingest.export_for_stream)")
    DispatchService(params, p_report, args.run_id).run()


if __name__ == "__main__":
    main()
