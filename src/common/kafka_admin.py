"""Kafka topic administration: wait for the broker, create topics, reset between runs.

    uv run python -m common.kafka_admin wait|create|reset
"""

from __future__ import annotations

import sys
import time

from confluent_kafka.admin import AdminClient, NewTopic

from common.config import load_config

#: topics wiped between experiment runs (nta-equity is static and compacted)
RUN_TOPICS = ("complaint_events", "dispatch_requests", "assignments", "backlog_log")


def admin() -> AdminClient:
    return AdminClient({"bootstrap.servers": load_config()["stream"]["bootstrap_servers"]})


def wait(timeout_s: float = 120) -> None:
    deadline = time.time() + timeout_s
    while True:
        try:
            admin().list_topics(timeout=5)
            return
        except Exception:  # noqa: BLE001 - broker not up yet
            if time.time() > deadline:
                raise
            time.sleep(2)


def _new_topic(name: str, compact: bool = False) -> NewTopic:
    config = {"max.message.bytes": str(10 * 1024 * 1024)}
    if compact:
        config["cleanup.policy"] = "compact"
    return NewTopic(name, num_partitions=1, replication_factor=1, config=config)


def create(names: list[str] | None = None) -> None:
    topics = load_config()["stream"]["topics"]
    a = admin()
    existing = set(a.list_topics(timeout=10).topics)
    wanted = [(t, k == "nta_equity") for k, t in topics.items() if names is None or k in names]
    new = [_new_topic(t, compact) for t, compact in wanted if t not in existing]
    for t, fut in a.create_topics(new).items() if new else []:
        fut.result()
        print(f"created {t}")


def reset() -> None:
    """Delete and recreate the per-run topics (state stores are reset via a fresh application.id)."""
    topics = load_config()["stream"]["topics"]
    names = [topics[k] for k in RUN_TOPICS]
    a = admin()
    existing = set(a.list_topics(timeout=10).topics)
    doomed = [n for n in names if n in existing]
    if doomed:
        for fut in a.delete_topics(doomed).values():
            fut.result()
        while set(doomed) & set(a.list_topics(timeout=10).topics):  # deletion is asynchronous
            time.sleep(0.5)
    deadline = time.time() + 60
    while True:
        try:
            create(list(RUN_TOPICS))
            return
        except Exception:  # noqa: BLE001 - "marked for deletion" race, retry
            if time.time() > deadline:
                raise
            time.sleep(1)


def main() -> None:
    cmd = sys.argv[1] if len(sys.argv) > 1 else "create"
    if cmd == "wait":
        wait()
    elif cmd == "create":
        create()
    elif cmd == "reset":
        reset()
    else:
        raise SystemExit(f"unknown command {cmd!r}; use wait|create|reset")


if __name__ == "__main__":
    main()
