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
- MapPLUTO — Socrata `64uk-42ks` (residential units per BBL, for the building-size check).
- Secrets live in `.env` (never commit): `CENSUS_API_KEY`, `SOCRATA_APP_TOKEN`. See `.env.example`.
  Both are optional: ACS falls back to keyless summary files, and the 311 download is chunked by
  week, cached in `data/raw/heat_311_chunks/` and resumable under throttling.

## Architecture
- **Python**: ingest, under-reporting estimation, LP optimizer, evaluation.
- **Java 21 + Kafka Streams** (`stream-java/`, package `com.fair311`): streaming layer (course requirement).
- Python and Java communicate **only through Kafka topics carrying JSON messages**.
  Message contracts are the JSON Schemas in `schemas/` (explained in `docs/schemas.md`). Both sides
  validate against them in tests; change the schema first, then both sides.
- **Dashboard**: FastAPI backend (`src/dashboard`) + React/TS/Vite/Leaflet frontend (`frontend/`).
  `KafkaEngine` makes the backend the dispatch service and drives the Java replayer in lockstep
  (`--run-ids` for side-by-side); `OfflineEngine` plays precomputed traces in `results/demo/`
  (`dashboard.traces`) and needs no Kafka. The backend falls back to offline when no broker answers.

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

## Replicated study
- `evaluate.run_experiments` (in-process by default): 8 fixed 4-week real windows (7-day warm-up and
  drain, metrics only on reports inside the window) + 10 semi-synthetic seeds; policies A FCFS,
  B efficiency LP (**the baseline**), C fair LP observed, D fair LP corrected, ε ∈ {0,0.1,0.25,0.5},
  E efficiency LP corrected (ablation: proactive search without fairness), plus max-min. Bootstrap
  CIs, paired Wilcoxon vs B with Holm. Sensitivity: inspectors and cycle hours. Robustness
  (`--only robustness`): reporting gradients incl. reversed, proactive hit rates, hurdle reporting.
- `evaluate.feedback`: consecutive semi-synthetic seasons in which each NTA's reporting probability
  responds to its SLA failures (feedback loop).
- Outputs: `results/*.csv|json|tables.md`, `figures/*.png` (300 dpi); interpretation in
  `results/RESULTS.md`. `--quick` for a smoke run, `--plot-only` to redraw figures.
- Never claim to beat HPD's real operations: compare only with the efficiency-only baseline.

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
- Data in `data/raw` and `data/processed` (gitignored). Figures in `figures/`, tables in `results/`
  (`results/runs/` is gitignored scratch).
- Run Python modules as `uv run python -m <package>.<module>`. The repo is developed on Windows without
  `make`: the README gives PowerShell equivalents of every Makefile target. Java commands need
  `JAVA_HOME` set to Gradle's Java 21 toolchain (`gradlew -q printJavaHome`).

## Folder structure
```
config.yaml  schemas/  src/{common,ingest,estimate,optimize,evaluate,dashboard}  frontend/
stream-java/  tests/ (+ tests/reports/)  tools/test_report.py  results/ (+ results/demo/)
figures/  docs/ (+ Overview, Architecture, Results, Paper_guide, TEST_REPORT.md, screenshots/)  notebooks/  data/{raw,processed}
```

## Commands
- Tests: `uv run pytest` (markers: `slow`, `data`, `kafka`; the Kafka test skips without a broker),
  `stream-java/gradlew test`. Full report: `uv run python tools/test_report.py` → `docs/TEST_REPORT.md`.
- Lint: `uv run ruff check src tests tools`, `uv run mypy src`, `cd frontend && npm run typecheck`.
- Study: `uv run python -m evaluate.run_experiments [--quick] [--only main|sensitivity] [--plot-only]`.
- Dashboard: `cd frontend && npm run build`, then `uv run python -m dashboard.app [--offline]` (port 8000);
  regenerate offline traces with `uv run python -m dashboard.traces`.
