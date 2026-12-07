# Bias-Aware Fair Dispatch of Housing Inspectors from 311 Heating Complaints

## Problem
NYC HPD inspectors respond to 311 HEAT/HOT WATER complaints. Some neighbourhoods
under-report, so dispatch driven by raw complaint counts under-serves them.

## Data
- NYC 311 Service Requests 2020–present — Socrata `erm2-nwe9`, filter
  `complaint_type = 'HEAT/HOT WATER'` and `agency = 'HPD'`.
- 2020 NTA boundaries — Socrata `9nt8-h7nd`.
- 2020 census tract → NTA equivalency — Socrata `hm78-6dwm`.
- US Census ACS 2020–2024 5-year: median household income (B19013) and tenure (B25003) by tract.
- Secrets live in `.env` (never commit): `CENSUS_API_KEY`, `SOCRATA_APP_TOKEN`. See `.env.example`.

## Architecture
- **Python**: ingest, under-reporting estimation, LP optimizer, evaluation.
- **Java 21 + Kafka Streams** (`stream-java/`, package `com.fair311`): streaming layer (course requirement).
- Python and Java communicate **only through Kafka topics carrying JSON messages**.
  Message contracts are in `docs/schemas.md`; keep both sides in sync when changing them.

## Pipeline
1. Java replayer streams complaints (`complaint-events`) in event-time order.
2. Kafka Streams keeps per-NTA backlog and waiting times; joins `nta-equity`; emits `dispatch-requests` each cycle.
3. Python service estimates true demand (correcting under-reporting) and solves a
   fairness-constrained assignment LP every cycle.
4. Inspector assignments (`assignments`) flow back into the stream and close backlog.

## Experiment backends
- `evaluate.run_experiments --backend kafka` runs the real stack (Docker Kafka + Java + Python service).
- `--backend inprocess` uses `src/evaluate/simulator.py`, a Python mirror of the Java topology in
  lockstep mode. `tests/test_simulator.py` and `BacklogAppTest.java` share one scenario with
  identical expected values. **Any change to backlog semantics must be made on both sides.**

## Research framing
- Fairness unit: NTAs grouped into income quartiles (Q1 = lowest income).
- Contribution: combining under-reporting correction with online fair dispatch.
- Validate the correction on semi-synthetic data with known reporting rates.
- Findings so far (see notebooks/01_motivation.ipynb, docs/estimator.md): raw data shows
  low-income NTAs report *more* per renter household (3.3x Q4) and close *faster*. ZT-NegBin is
  not identified on real data (heavy-tailed repeat counts), so dispatch uses ZT-Poisson on real
  data. Capacity (35 inspectors x 4 per 4h cycle) is calibrated so FCFS reproduces HPD's 37h median wait.

## Style
- Typed, modular Python (`src/{common,ingest,estimate,optimize,evaluate}`), managed with `uv`.
- Idiomatic Java 21, Gradle.
- All tunable parameters in `config.yaml` (no magic numbers in code).
- Data in `data/raw` and `data/processed` (gitignored). Figures in `reports/figures`.
- Run Python modules as `uv run python -m <package>.<module>`.
