# Requires: uv, a JDK >= 17 to launch Gradle (Java 21 toolchain is auto-provisioned), Docker for Kafka.
PY := uv run python -m
GRADLE := cd stream-java && ./gradlew
# the installed launcher runs on Gradle's Java 21 toolchain (the system JDK may be older)
JAVA21_HOME = $(shell cd stream-java && ./gradlew -q printJavaHome)
JAVA_BIN = JAVA_HOME="$(JAVA21_HOME)" stream-java/build/install/fair311-stream/bin/fair311-stream
RUN_ID ?= demo
SEASON_FILE ?= data/processed/complaints_replay_real.jsonl
SPEEDUP ?= 3600
BACKEND ?= inprocess

.PHONY: setup java-dist ingest equity estimate validate export test test-py test-java lint \
        kafka-up kafka-down topics reset seed replay streams dispatch experiments clean

setup: java-dist
	uv sync

java-dist:
	$(GRADLE) installDist

# ---- data & estimation ----------------------------------------------------
ingest:
	$(PY) ingest.download_311

equity:
	$(PY) ingest.build_nta_equity

estimate:
	$(PY) estimate.underreporting

validate:
	$(PY) estimate.validate

export:
	$(PY) ingest.export_for_stream --dataset real

# ---- tests ------------------------------------------------------------------
test: test-py test-java

test-py:
	uv run pytest -q

test-java:
	$(GRADLE) test

lint:
	uv run ruff check src tests
	uv run mypy src

# ---- Kafka ------------------------------------------------------------------
kafka-up:
	docker compose up -d kafka
	$(PY) common.kafka_admin wait
	$(PY) common.kafka_admin create

kafka-down:
	docker compose down -v

topics:
	$(PY) common.kafka_admin create

reset:
	$(PY) common.kafka_admin reset

seed: topics
	$(JAVA_BIN) seed data/processed/nta_equity.jsonl

replay:
	$(JAVA_BIN) replay $(SEASON_FILE) --run-id $(RUN_ID) --speedup $(SPEEDUP)

streams:
	$(JAVA_BIN) backlog --run-id $(RUN_ID)

dispatch:
	$(PY) optimize.service --run-id $(RUN_ID) --p-report data/processed/p_report_real.json

# ---- experiments ------------------------------------------------------------
experiments:
	$(PY) evaluate.run_experiments --backend $(BACKEND)

clean:
	rm -rf reports/runs stream-java/build
