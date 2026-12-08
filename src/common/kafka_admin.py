"""Kafka topic administration: wait for the broker, create topics, reset between runs.

    uv run python -m common.kafka_admin wait|create|reset
"""

from __future__ import annotations

import sys
import time

from confluent_kafka import KafkaError, KafkaException
from confluent_kafka.admin import AdminClient, NewTopic

from common.config import load_config

#: topics wiped between experiment runs (nta-equity is static and compacted)
RUN_TOPICS = ("complaint_events", "dispatch_requests", "assignments", "backlog_log")
#: application.id prefix of BacklogApp; its internal topics and consumer groups start with it
STREAMS_APP_PREFIX = "fair311-backlog-"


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
    else:
        # Records carry historical event times (e.g. Jan 2025) as their timestamps. With the default
        # 7-day time retention the broker's periodic retention check deletes them mid-run.
        config["retention.ms"] = "-1"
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
    """Return the broker to a clean slate for a new run.

    Deletes and recreates the per-run topics, and deletes every BacklogApp's Kafka Streams
    internal topics (``<application.id>-backlog-store-changelog``) and consumer groups. Without
    this, a BacklogApp reusing a ``run_id`` would restore its state store from the old changelog
    and start with the previous run's backlog (its ``--reset`` only wipes the local state dir).
    Call it only while no BacklogApp is running.
    """
    topics = load_config()["stream"]["topics"]
    names = [topics[k] for k in RUN_TOPICS]
    a = admin()
    _delete_streams_groups(a)
    existing = set(a.list_topics(timeout=10).topics)
    doomed = [n for n in existing if n in names or n.startswith(STREAMS_APP_PREFIX)]
    if doomed:
        for fut in a.delete_topics(doomed).values():
            fut.result()
        while set(doomed) & set(a.list_topics(timeout=10).topics):  # deletion is asynchronous
            time.sleep(0.5)
    deadline = time.time() + 60
    while True:
        try:
            create()  # all topics: on a fresh broker nta-equity is missing too, and the seeder would hang
            return
        except Exception:  # noqa: BLE001 - "marked for deletion" race, retry
            if time.time() > deadline:
                raise
            time.sleep(1)


def _delete_streams_groups(a: AdminClient, timeout_s: float = 90) -> None:
    """Delete BacklogApp consumer groups (committed offsets would outlive the recreated topics).

    A BacklogApp that was killed rather than closed stays a group member until its session
    times out (45 s by default), and the broker refuses to delete a non-empty group, so retry.
    """
    deadline = time.time() + timeout_s
    while True:
        listing = a.list_consumer_groups().result(timeout=10)
        groups = [g.group_id for g in listing.valid if g.group_id.startswith(STREAMS_APP_PREFIX)]
        if not groups:
            return
        busy = []
        for group, fut in a.delete_consumer_groups(groups).items():
            try:
                fut.result()
            except KafkaException as e:
                if e.args[0].code() != KafkaError.NON_EMPTY_GROUP:
                    raise
                busy.append(group)
        if not busy:
            return
        if time.time() > deadline:
            raise RuntimeError(f"consumer groups still have live members: {busy}; is a BacklogApp running?")
        time.sleep(2)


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
