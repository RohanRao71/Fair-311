# Requires: uv, Java 21 toolchain (auto-provisioned by Gradle), Docker for Kafka.
PY := uv run python -m
GRADLE := cd stream-java && ./gradlew

.PHONY: setup ingest equity export estimate test test-py test-java lint \
        kafka-up kafka-down topics seed replay streams dispatch experiments clean

setup:
	uv sync
	$(GRADLE) build -x test

ingest:
	$(PY) ingest.download_311

equity:
	$(PY) ingest.build_nta_equity

export:
	$(PY) ingest.export_for_stream

estimate:
	$(PY) estimate.underreporting

test: test-py test-java

test-py:
	uv run pytest -q

test-java:
	$(GRADLE) test

lint:
	uv run ruff check src tests
	uv run mypy src

# ---- Kafka ---------------------------------------------------------------
kafka-up:
	docker compose up -d kafka
	$(PY) common.kafka_admin wait

kafka-down:
	docker compose down -v

topics:
	$(PY) common.kafka_admin create

seed: topics
	$(GRADLE) run --args="seed ../data/processed/nta_equity.jsonl"

replay:
	$(GRADLE) run --args="replay ../data/processed/complaints_replay.jsonl --speedup 3600"

streams:
	$(GRADLE) run --args="backlog"

dispatch:
	$(PY) optimize.service

experiments:
	$(PY) evaluate.run_experiments

clean:
	rm -rf reports/runs stream-java/build
