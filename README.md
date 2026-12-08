# fair-311: Bias-aware fair dispatch of housing inspectors

NYC's housing agency (HPD) sends inspectors in response to 311 heat and hot-water complaints. Some
neighbourhoods report problems less often than others, so a dispatcher driven by raw complaint
counts can systematically under-serve them. This project replays real 311 complaints through a
streaming pipeline (Java 21 + Kafka Streams) and, every 4-hour cycle, assigns inspectors with a
linear program (Python) that **(1) corrects the observed backlog for neighbourhood under-reporting**
and **(2) bounds the gap in service between income quartiles**. A replicated study compares it with
an efficiency-only optimizer that stands in for current practice, on real data and on
semi-synthetic data where the true number of problems is known. A web dashboard shows the replay live.

![Live replay](docs/screenshots/dashboard_live.png)
![Side-by-side: efficiency-only vs fair with correction](docs/screenshots/dashboard_side_by_side.png)
![Results page](docs/screenshots/dashboard_results.png)

**Key result.** On semi-synthetic data, where the true problems are known, correcting for
under-reporting plus a fairness constraint cuts the income-quartile gap in unresolved heating
problems from 35 to 21 percentage points compared with efficiency-only dispatch (10/10 seeds). On real
2024-25 complaints the policies are practically equal, because low-income neighbourhoods already
report more. See [Results summary](#results-summary) and [results/RESULTS.md](results/RESULTS.md).

---

## Contents
1. [Prerequisites](#prerequisites)
2. [Setup](#setup)
3. [How to run (in order)](#how-to-run-in-order)
4. [Demo script (5 minutes)](#demo-script-5-minutes)
5. [Troubleshooting](#troubleshooting)
6. [Results summary](#results-summary)
7. [Project layout and documentation](#project-layout-and-documentation)

## Prerequisites

| Tool | Version | Check | Used for |
|---|---|---|---|
| Python | ≥ 3.12 | `python --version` | pipeline, optimizer, experiments, backend |
| uv | ≥ 0.5 | `uv --version` | Python environment ([install](https://docs.astral.sh/uv/getting-started/installation/)) |
| Java (JDK) | ≥ 17 to launch Gradle | `java -version` | Gradle auto-downloads the Java 21 toolchain the stream app needs |
| Docker | Docker Desktop / Engine with Compose v2 | `docker --version` and `docker compose version` | Kafka broker (only for the live pipeline; the offline demo does not need it) |
| Node.js + npm | Node ≥ 18 | `node --version` and `npm --version` | dashboard frontend |
| Git | any | `git --version` | clone |

API keys (free): a **US Census API key** ([sign up](https://api.census.gov/data/key_signup.html)) and a
**Socrata app token** for NYC Open Data (sign in at data.cityofnewyork.us → *Developer settings* →
*Create new app token*). They are only needed to download the raw data (step 1 below).

## Setup

**Windows PowerShell** (commands are the same on Linux/macOS except where shown):

```powershell
# 1. clone
git clone https://github.com/RohanRao71/Fair-311.git
cd Fair-311

# 2. secrets (optional): copy the template and fill in CENSUS_API_KEY and SOCRATA_APP_TOKEN
Copy-Item .env.example .env          # Linux/macOS: cp .env.example .env
notepad .env                         # Linux/macOS: $EDITOR .env

# 3. Python environment (creates .venv from uv.lock)
uv sync

# 4. frontend dependencies and production build
cd frontend; npm install; npm run build; cd ..          # Linux/macOS: (cd frontend && npm install && npm run build)

# 5. Java stream app: build the launcher (first run downloads Gradle and the Java 21 toolchain)
cd stream-java; .\gradlew.bat installDist; cd ..        # Linux/macOS: (cd stream-java && ./gradlew installDist)

# 6. Kafka broker (Docker Desktop must be running)
docker compose up -d kafka
uv run python -m common.kafka_admin wait
uv run python -m common.kafka_admin create
```

The Java launcher must run on the Java 21 toolchain Gradle downloaded. In each PowerShell
window where you start a Java command, set:

```powershell
$env:JAVA_HOME = (stream-java\gradlew.bat -p stream-java -q printJavaHome)
# Linux/macOS: export JAVA_HOME=$(cd stream-java && ./gradlew -q printJavaHome)
```

On Linux/macOS every step also has a `make` target (`make setup`, `make kafka-up`, …; see the `Makefile`).

## How to run (in order)

Run from the repository root. Steps 1–3 download public data and take a while (the API keys are
optional: without them NYC Open Data throttles harder and ACS comes from keyless summary files); their outputs are in
`data/` (gitignored). **The committed `results/` and `results/demo/` mean you can skip straight to
step 9 or 10 to present.**

| # | Command (PowerShell) | What it does | Expected output | What it means |
|---|---|---|---|---|
| 1 | `uv run python -m ingest.download_311` | Downloads 311 HEAT/HOT WATER complaints (HPD) for the 2023-24 and 2024-25 heating seasons from NYC Open Data | `Total rows: …` per season, missing-value shares, `wrote …heat_311.parquet` | Raw complaint table is in `data/processed/` |
| 2 | `uv run python -m ingest.build_nta_equity` | Downloads NTA boundaries + ACS income/tenure, builds income quartiles, joins complaints to NTAs | `NTA quartile summary:` table and `complaints with NTA: 99.x%` | Equity table, NTA map and `figures/nta_income_quartiles.png` exist |
| 3 | `uv run python -m estimate.underreporting` then `uv run python -m estimate.validate` | Estimates per-NTA reporting rates; validates the estimators on semi-synthetic data | Per-quartile estimates per season; a bias/error table per scenario | `results/estimator_validation.csv`, `figures/estimator_validation.png` |
| 3b | `uv run python -m estimate.building_size` | Real-data check: re-fits reporting rates within building-size bands (PLUTO units) | a per-quartile table of raw, per-band and size-standardised reporting probabilities | `results/building_size_check.csv` |
| 4 | `uv run python -m ingest.export_for_stream --dataset real` | Writes the replay files for Java (complaints JSONL, equity JSONL, reporting rates) | file paths and `280,396 reports` | Inputs for the stream are ready |
| 5 | `docker compose up -d kafka` then `uv run python -m common.kafka_admin create` | Starts the single-node Kafka broker and creates the 5 topics | `Container fair311-kafka Started`, `created complaint-events` … | Broker on `localhost:9092` |
| 6 | `stream-java\build\install\fair311-stream\bin\fair311-stream.bat seed data\processed\nta_equity.jsonl` | Publishes the NTA equity table to the compacted `nta-equity` topic | `seeded 262 NTAs to nta-equity` | Kafka Streams can join complaints to quartiles |
| 7 | Terminal A: `stream-java\build\install\fair311-stream\bin\fair311-stream.bat backlog --run-id demo` | Starts the Kafka Streams app (per-NTA backlog, 4-hour snapshots) | `BacklogApp running, run_id=demo, cycle=PT4H` | Waiting for complaints |
| 7 | Terminal B: `uv run python -m optimize.service --run-id demo --p-report data\processed\p_report_real.json` | Starts the Python LP dispatch service (fair LP, corrected demand, ε = 0.1 by default) | `dispatch service up: DispatchParams(...)` | Answers every dispatch request with an assignment |
| 7 | Terminal C: `stream-java\build\install\fair311-stream\bin\fair311-stream.bat replay data\processed\complaints_replay_real.jsonl --run-id demo --speedup 3600` | Replays the season in event-time order (1 simulated hour per second) | periodic `replayed n / total` lines, then `replay done: … complaints in …s` | The closed loop is running through Kafka |
| 8 | `uv run python -m evaluate.run_experiments` | Replicated study: every policy (A–E) on 8 real 4-week windows and 10 semi-synthetic seeds, plus sensitivity and robustness variants; bootstrap CIs, Wilcoxon tests, figures | progress lines `[k/N …]`, then the main tables; about 30 min on 4 workers (`--quick`: ~10 min) | `results/*.csv`, `results/summary.json`, `results/tables.md`, `figures/*.png` |
| 8b | `uv run python -m evaluate.feedback` | Feedback-loop study: consecutive semi-synthetic seasons in which reporting responds to service | per-chain progress lines, then a last-season table | `results/feedback_*.csv`, `figures/feedback_loop.png` |
| 9 | `uv run python -m dashboard.traces` | Precomputes the offline demo: the demo week under every policy | `real D. Fair LP, corrected demand ε=0.1  43 frames` … | `results/demo/` (already committed) |
| 10 | `uv run python -m dashboard.app` | Starts the dashboard backend and serves the built frontend on http://localhost:8000; uses Kafka live if a broker answers, else offline playback | `Uvicorn running on http://127.0.0.1:8000` | Open the URL in a browser |
| 10b | `uv run python -m dashboard.app --offline` | **Offline demo mode**: never touches Kafka or Docker, plays `results/demo` | same as above; badge shows *OFFLINE playback* | The safe fallback for the presentation |
| 10c | `cd frontend; npm run dev` (with step 10 running) | Frontend dev server with hot reload | `Local: http://localhost:5173/` | Only for changing the UI |
| 11 | `uv run pytest -q` | Python tests (verification, validation, Kafka integration if a broker is up) | `77 passed` (76 + 1 deselected with `-m "not kafka"`) | Use `-m "not kafka"` to skip the integration test, `-m "not slow"` for a 30-second run |
| 11 | `cd stream-java; .\gradlew.bat test; cd ..` | Java tests (TopologyTestDriver, JSON Schema contracts) + JaCoCo coverage | `BUILD SUCCESSFUL` | |
| 12 | `uv run python tools/test_report.py` | Runs both suites with coverage and writes the report | pass counts and coverage, `docs/TEST_REPORT.md` updated | JUnit XML + coverage HTML in `tests/reports/` |

## Demo script (5 minutes)

Before the talk: start Docker Desktop and `docker compose up -d kafka` (optional), then
`uv run python -m dashboard.app` and open http://localhost:8000. If anything about Kafka misbehaves,
stop it and run `uv run python -m dashboard.app --offline`: every screen works the same.

1. **The problem (0:00–0:45).** *Live replay* tab, nothing running. "Each polygon is a NYC
   neighbourhood. HPD inspectors answer heat complaints. If some neighbourhoods report less,
   dispatching by complaints alone sends inspectors where people complain, not where the
   problems are." Point at the legend: colour is open backlog per 1,000 renter households.
2. **The pipeline (0:45–1:30).** Point at the badge (*LIVE · Kafka* or *OFFLINE playback*).
   "Complaints are replayed from the real 311 feed through Kafka; a Kafka Streams app keeps the
   backlog per neighbourhood and every 4 hours asks the Python optimizer whom to inspect."
3. **Run the baseline (1:30–2:15).** Data = *Semi-synthetic (truth known)*, Policy =
   *B. Efficiency-only*, Speed = 4, **Start**. "This is our model of current practice: serve the
   most urgent backlog." Show the fairness panel: coverage gap and the per-quartile bars.
4. **Side by side (2:15–3:30).** *Side-by-side* tab, *Compare B with* = *D. Fair + under-reporting
   correction*, ε = 0.1, **Start**. Hover over a Bronx NTA. Read one decision-log line aloud, e.g.
   "Q1 +63, Q4 −123 … coverage gap 0.26 → 0.03". "The optimizer moves inspections towards
   neighbourhoods whose problems are under-reported, and the gap between rich and poor
   neighbourhoods closes." **Pause** to point at a line, then **Resume**.
5. **Fairness knob (3:30–4:00).** Move ε from 0.1 to 0.5 and **Start** again: the gap widens
   slightly and the high-income areas wait less. "ε is the price we are willing to pay."
6. **Evidence (4:00–5:00).** *Results* tab: the headline cards, then the main table (bootstrap CIs,
   Wilcoxon p-values vs B) and the price-of-fairness figure. Close with the honest part: "On the
   real data, low-income areas already report more, so the fair policy changes little there;
   the gains appear when reporting is biased, which we can only verify on semi-synthetic data.
   We compare against a model of current practice, not HPD's real decisions, which are not public."

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `failed to connect to the docker API … dockerDesktopLinuxEngine` / `Cannot connect to the Docker daemon` | Docker Desktop is not running | Start Docker Desktop, wait for "Engine running", then `docker compose up -d kafka`. Or present with `uv run python -m dashboard.app --offline` |
| `Bind for 0.0.0.0:9092 failed: port is already allocated` | Another Kafka (or an old container) holds port 9092 | `docker ps` → `docker stop <id>`; on Windows find the process with `netstat -ano \| findstr :9092` and `Stop-Process -Id <pid>`. Or change the port mapping in `docker-compose.yml` **and** `stream.bootstrap_servers` in `config.yaml` |
| Dashboard badge says *offline mode* although Docker runs | Broker not ready, or the Java launcher is not built | `uv run python -m common.kafka_admin wait`; build with `cd stream-java; .\gradlew.bat installDist` |
| `HTTP 503` during step 1 | NYC Open Data throttles clients without an app token | Wait: the download retries with back-off, caches every finished week in `data/raw/heat_311_chunks/` and resumes from there when re-run. A `SOCRATA_APP_TOKEN` in `.env` makes it much faster |
| `UnsupportedClassVersionError` / `class file version 65.0` when starting a Java command | The launcher is running on Java 17 | Set `$env:JAVA_HOME = (stream-java\gradlew.bat -p stream-java -q printJavaHome)` in that window |
| `Address already in use` on port 8000 | Another dashboard instance | `uv run python -m dashboard.app --port 8001` |
| Blank page at http://localhost:8000 | Frontend not built | `cd frontend; npm install; npm run build` |
| `MemoryError` during experiments | Too many worker processes | Lower `experiments.workers` in `config.yaml` (each needs ~1.3 GB) or pass `--workers 2` |
| `UnicodeEncodeError … 'charmap'` when printing results on Windows | Legacy console code page | Run `$env:PYTHONIOENCODING = "utf-8"` first (the experiment runner already reconfigures its own output) |

## Results summary

The replicated study (8 fixed 4-week real-data windows, 10 semi-synthetic seeds, 72-hour SLA,
35 inspectors × 4 inspections per 4-hour cycle) is interpreted in
**[results/RESULTS.md](results/RESULTS.md)**; raw numbers are in `results/`.

Baseline **B** is an efficiency-only LP that models current practice. We do not compare against
HPD's real decisions, which are not public. **D** is the fair LP on corrected demand with ε = 0.1.

| | B: efficiency-only | D: fair + correction | Paired evidence |
|---|---|---|---|
| Semi-synthetic: worst-quartile true problems unresolved | 75.4% | **67.7%** | better in 10/10 seeds, Holm p = 0.023 |
| Semi-synthetic: income-quartile gap in unresolved problems | 35.1 pp | **20.7 pp** | 10/10, p = 0.023 |
| Semi-synthetic: worst-quartile *reported* SLA failures (the cost) | 36.7% | 40.5% | worse in 10/10 |
| Semi-synthetic: inspector utilisation (proactive search; 52% finds nothing) | 72% | 81% | |
| Real: reports waiting > 72 h | 18.4% | 17.8% | 5 better / 1 worse / 2 tied of 8 windows, not significant |

- **The gains depend on the correction.** Fairness constraints on observed complaints alone (C) leave
  the true-problem gap at 33.7 pp. Correction without fairness (E) closes it only to 31.2 pp:
  both parts are needed.
- **Robust to the direction of the bias.** D helps under every tested reporting gradient, reversed
  included, and at a proactive hit rate of 10%. It stops helping when repeat reports carry no
  information about first reports (hurdle scenario).
- **Over five simulated seasons with a feedback loop** (reporting falls where service is late),
  efficiency-only dispatch widens the gap from 35 to 45 pp; D narrows it from 21 to 10 pp, partly
  because Q4's reported service gets worse.
- **Building size** (MapPLUTO) explains about 30% of the higher reporting in low-income NTAs.
- **On the real complaints all optimised policies perform alike**, because low-income NTAs
  already report 3.3× more per renter household.
- **Capacity matters far more than the policy on real data.** At 25 inspectors, worst-quartile SLA
  failures are about 42%; at 45 they are about 6%.

![Price of fairness](figures/price_of_fairness.png)

## Project layout and documentation

```
config.yaml              every tunable parameter (no magic numbers in code)
schemas/                 JSON Schemas of the Kafka messages (single source for Java and Python)
src/common               config, Socrata client, Kafka admin, plotting style
src/ingest               311 + Census download, NTA equity table, export for the stream
src/estimate             under-reporting estimators (ZT-Poisson / ZT-NegBin) + semi-synthetic data
src/optimize             dispatch LPs (FCFS, efficiency, fair, max-min) + Kafka dispatch service
src/evaluate             simulator (Python mirror of the topology), metrics, statistics,
                         replicated study (run_experiments), figures, Kafka experiment runner
src/dashboard            FastAPI backend: live Kafka / offline engines, frames, demo traces
frontend/                React + TypeScript (Vite) + Leaflet dashboard
stream-java/             Java 21 + Kafka Streams: replayer, equity seeder, BacklogApp
tests/                   pytest suite; tests/reports/ = JUnit XML, coverage HTML, summary
tools/test_report.py     runs every suite and writes docs/TEST_REPORT.md
results/                 experiment CSV/JSON, RESULTS.md, demo traces (results/demo)
figures/                 all figures (300 dpi PNG)
notebooks/               motivation analysis
docs/                    design documents and test report
data/raw, data/processed downloaded / derived data (gitignored)
```

- [docs/Overview.md](docs/Overview.md): the project in one document (problem, data, features, flow, V&V, results)
- [docs/Architecture.md](docs/Architecture.md): high- and low-level architecture
- [docs/Results.md](docs/Results.md): comparison with existing dispatch approaches and why the method works
- [docs/Paper_guide.md](docs/Paper_guide.md): guide to writing the research paper (related work, maths, setup)
- [results/RESULTS.md](results/RESULTS.md): every table and figure of the study, interpreted
- [docs/TEST_REPORT.md](docs/TEST_REPORT.md): every test, its category and result, coverage
- [docs/formulation.md](docs/formulation.md): dispatch LP formulation
- [docs/estimator.md](docs/estimator.md): under-reporting estimator and its validation
- [docs/topology.md](docs/topology.md): Kafka Streams topology, timing and late-event semantics
- [docs/schemas.md](docs/schemas.md): Kafka topic contracts
- [CHANGELOG.md](CHANGELOG.md): what changed
