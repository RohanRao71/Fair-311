# Requires: uv, a JDK >= 17 to launch Gradle (Java 21 toolchain is auto-provisioned), Docker for Kafka,
# Node.js >= 18 for the dashboard frontend. On Windows without make, run the commands in README.md.
PY := uv run python -m
GRADLE := cd stream-java && ./gradlew
# the installed launcher runs on Gradle's Java 21 toolchain (the system JDK may be older)
JAVA21_HOME = $(shell cd stream-java && ./gradlew -q printJavaHome)
JAVA_BIN = JAVA_HOME="$(JAVA21_HOME)" stream-java/build/install/fair311-stream/bin/fair311-stream
RUN_ID ?= demo
SEASON_FILE ?= data/processed/complaints_replay_real.jsonl
SPEEDUP ?= 3600
BACKEND ?= inprocess

.PHONY: setup java-dist frontend-install ingest equity estimate validate export test test-py test-java \
        test-kafka test-report lint kafka-up kafka-down topics reset seed replay streams dispatch \
        experiments experiments-quick feedback building-size traces frontend dashboard dashboard-offline frontend-dev clean

setup: java-dist frontend-install
	uv sync

java-dist:
	$(GRADLE) installDist

frontend-install:
	cd frontend && npm install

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

test-kafka:  # integration test only (needs `make kafka-up java-dist`)
	uv run pytest -q -m kafka

test-report:  # all suites + coverage -> tests/reports/ and docs/TEST_REPORT.md
	uv run python tools/test_report.py

lint:
	uv run ruff check src tests tools
	uv run mypy src
	cd frontend && npm run typecheck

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
experiments:  # replicated study + sensitivity -> results/, figures/ (~1 h on 3 workers)
	$(PY) evaluate.run_experiments --backend $(BACKEND)

experiments-quick:  # 2 windows / 2 seeds smoke test (~6 min)
	$(PY) evaluate.run_experiments --quick --only main

feedback:  # feedback-loop study (consecutive seasons; reporting responds to service)
	$(PY) evaluate.feedback

building-size:  # real-data check of the estimator against building size (PLUTO)
	$(PY) estimate.building_size

# ---- dashboard --------------------------------------------------------------
traces:  # precompute offline demo traces -> results/demo/
	$(PY) dashboard.traces

frontend:
	cd frontend && npm run build

dashboard: frontend  # http://localhost:8000 (Kafka live when a broker answers, else offline)
	$(PY) dashboard.app

dashboard-offline: frontend  # presentation fallback: never touches Kafka/Docker
	$(PY) dashboard.app --offline

frontend-dev:  # hot-reload UI on http://localhost:5173 (run `make dashboard` alongside)
	cd frontend && npm run dev

clean:
	rm -rf results/runs stream-java/build frontend/dist
