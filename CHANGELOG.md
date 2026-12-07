# Changelog

All notable changes to this project are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.2.0] - 2026-12-07

### Added
- **Replicated policy study** (`evaluate.run_experiments`). It runs on 8 fixed 4-week real-data windows (each with a warm-up and a drain) and on 10 semi-synthetic seeds. Policies:
  - A: FCFS
  - B: efficiency-only LP
  - C: fair LP on observed demand
  - D: fair LP on corrected demand
  - C and D each at ε ∈ {0, 0.1, 0.25, 0.5}
  - max-min variants
- **Study outputs**:
  - Metrics per quartile and overall: SLA failures, mean and p90 wait, unresolved and true-unresolved share, worst quartile, gap, ratio, Gini, utilisation, wasted proactive inspections, price of fairness.
  - 95% bootstrap CIs, paired Wilcoxon tests against the efficiency-only baseline with Holm correction.
  - A correction on/off ablation and a sensitivity analysis over inspectors and cycle length.
  - Written to `results/` as CSV, JSON and `tables.md`.
- **Figures** in `figures/` at 300 dpi:
  - price of fairness
  - quartile bars with CIs
  - before/after NTA map
  - one-week failure time series
  - value of correction
  - sensitivity
- `results/RESULTS.md`: interpretation of every table and figure, including the limitations.
- **Dashboard**. A FastAPI backend (`src/dashboard`) with:
  - a live Kafka engine, where the backend is the dispatch service and drives the Java replayer in lockstep;
  - an offline playback engine (`--offline`, `results/demo/`) that needs no Kafka or Docker.
- **Dashboard frontend** (`frontend/`, React + TypeScript + Vite + Leaflet):
  - live map with policy selector, ε slider, speed, start/pause/reset
  - fairness panel and a decision log with one-line explanations
  - side-by-side comparison and a results page
- **JSON Schemas** for all five Kafka topics in `schemas/`, validated on both sides (`jsonschema`, networknt).
- **Tests**:
  - LP toy optima; hypothesis property tests (capacity, bounds, conservation); metric and statistics tests
  - schema contracts on both sides
  - replay determinism; API and WebSocket tests
  - validation (estimator recovery, FCFS reconstruction vs HPD, fair policies reduce the gap)
  - a Kafka end-to-end test, skipped without a broker
  - Java TopologyTestDriver tests for windows, the join, punctuation and late events, plus JaCoCo coverage
- `tools/test_report.py`: writes JUnit XML and coverage HTML to `tests/reports/`, and the test table to `docs/TEST_REPORT.md`.
- `ComplaintReplayer --run-ids R1,R2`: several closed loops on one complaint stream.
- Configuration: `experiments`, `sensitivity` and `demo` sections in `config.yaml`; SLA of 72 h.
- `CHANGELOG.md` and screenshots in `docs/screenshots/`.
- `docs/Overview.md`, `docs/Architecture.md`, `docs/Results.md` (comparison with existing approaches)
  and `docs/Paper_guide.md` (guide to writing the research paper).

### Changed
- Figures moved to `figures/` and result tables to `results/` (previously `reports/`). Figures are saved at 300 dpi.
- `docs/schemas.md` now points at the JSON Schemas; `docs/experiments.md` points at `results/RESULTS.md`.
- `README.md` was rewritten for setup, the run order, the demo script and troubleshooting.
- `ComplaintEvent` JSON omits absent fields instead of writing `null`. This was found by the new contract test.

### Fixed
- The Kafka experiment runner left an orphaned JVM on Windows: terminating the `.bat` launcher did not kill its child process. It now kills the whole process tree.
- **Stale Streams state in repeated Kafka runs.** `kafka_admin reset` now deletes BacklogApp's changelog topics and consumer groups. Before, a run reusing a `run_id` restored the previous run's backlog.
- **Data loss in Kafka runs.** Run topics are now created with `retention.ms = -1`. Records carry historical event timestamps, so the default 7-day retention deleted them mid-run.
- **Paired tests vs the baseline.** These compared nothing (n = 0, p = 1) because the baseline family name was used as a run key. An unknown baseline now raises an error.

## [0.1.0] - 2026-11

### Added
- Ingest of NYC 311 HEAT/HOT WATER complaints, NTA boundaries and ACS income and tenure; NTA income quartiles.
- Under-reporting estimators (zero-truncated Poisson and negative binomial) and semi-synthetic validation.
- Dispatch LPs (FCFS, efficiency, fair with ε, max-min) and the Kafka dispatch service.
- Java 21 Kafka Streams app (replayer, equity seeder, BacklogApp) and the Python simulator mirror.
- First single-run policy experiments and the motivation notebook.

[Unreleased]: https://github.com/RohanRao71/Fair-311/compare/v0.2.0...HEAD
[0.2.0]: https://github.com/RohanRao71/Fair-311/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/RohanRao71/Fair-311/releases/tag/v0.1.0
