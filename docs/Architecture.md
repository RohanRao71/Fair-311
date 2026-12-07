# Architecture

This document describes the system at two levels:
- **High level** (§1–§3): the components, how they talk to each other, and how a dispatch cycle flows.
- **Low level** (§4–§12): the modules, data structures, algorithms and timing rules inside each component.

Companion documents:
- [Overview.md](Overview.md): what the project is
- [formulation.md](formulation.md): the LP in full
- [estimator.md](estimator.md): the under-reporting estimator
- [topology.md](topology.md): Kafka Streams details
- [schemas.md](schemas.md): message contracts

---

## 1. System context

```mermaid
flowchart LR
    subgraph External data
        S311[(NYC Open Data<br/>311 requests<br/>erm2-nwe9)]
        NTA[(NYC Open Data<br/>2020 NTAs + tract equivalency)]
        ACS[(US Census API<br/>ACS 5-year B19013, B25003)]
    end
    subgraph fair-311
        ING[Ingest + equity<br/>Python]
        EST[Under-reporting<br/>estimator<br/>Python]
        STR[Streaming layer<br/>Java 21 + Kafka Streams]
        OPT[Dispatch optimizer<br/>Python LP service]
        EVAL[Evaluation + study<br/>Python]
        DASH[Dashboard<br/>FastAPI + React]
    end
    USER((Analyst /<br/>presenter))
    S311 --> ING
    NTA --> ING
    ACS --> ING
    ING --> EST
    ING --> STR
    EST --> OPT
    STR <-->|Kafka topics, JSON| OPT
    STR --> EVAL
    EVAL --> DASH
    STR <-->|Kafka| DASH
    DASH --> USER
```

The system is a **closed-loop dispatch simulator**:
1. It replays real (or semi-synthetic) 311 heat complaints in event-time order.
2. A streaming layer tracks each neighbourhood's backlog.
3. Every 4-hour cycle an optimizer decides where inspectors go.
4. The decisions flow back into the stream and close complaints.
5. Each policy is evaluated on the waits and service failures it produces.

## 2. High-level architecture

### 2.1 Layers

| Layer | Technology | Responsibility |
|---|---|---|
| **Data** | Python (`src/ingest`, `src/common`) with pandas, geopandas, Socrata, Census API | Download complaints, census tracts, NTA polygons. Build the NTA equity table (income quartile, renter households). Join complaints to NTAs. Group repeat reports into incidents. Export replay files. |
| **Estimation** | Python (`src/estimate`) with numpy, scipy | Estimate each NTA's probability that a heating problem is reported (ZT-Poisson / ZT-NegBin). Generate semi-synthetic seasons with known truth. |
| **Streaming** | Java 21, Kafka Streams 3.x, Kafka 4.1 (KRaft, Docker) (`stream-java/`) | Replay complaints. Keep per-NTA backlog state. Join equity. Emit a dispatch request every cycle. Apply assignments. Log resolutions. |
| **Optimization** | Python (`src/optimize`) with PuLP + HiGHS | Turn a backlog snapshot into an inspection allocation: FCFS, efficiency LP, fair LP or max-min LP, on raw or corrected demand. |
| **Evaluation** | Python (`src/evaluate`) | Score each run: metrics per quartile, bootstrap CIs, paired tests, figures. Includes the in-process mirror of the streaming layer for fast sweeps. |
| **Presentation** | FastAPI + uvicorn (`src/dashboard`), React 18 + TypeScript + Vite + Leaflet (`frontend/`) | Live or offline replay, side-by-side comparison, decision log, results page. |
| **Contracts** | JSON Schema draft 2020-12 (`schemas/`) | Single source of truth for every Kafka message. Validated by both languages in tests. |

### 2.2 The one rule that shapes everything

**Python and Java communicate only through Kafka topics carrying JSON messages.** There are no
shared libraries, RPC or database. This keeps the streaming layer, a course requirement, honest and
replaceable. It also means the same optimizer can run behind Kafka or inside the in-process
simulator without changing a line.

### 2.3 Component diagram (runtime, Kafka backend)

```mermaid
flowchart LR
    subgraph Java [Java 21 - stream-java]
        R[ComplaintReplayer]
        S[EquitySeeder]
        B[BacklogApp<br/>Kafka Streams]
    end
    subgraph Kafka [Kafka broker - 1 partition per topic]
        T1[(complaint-events)]
        T2[(nta-equity<br/>compacted)]
        T3[(dispatch-requests)]
        T4[(assignments)]
        T5[(backlog-log)]
    end
    subgraph Py [Python]
        D[optimize.service<br/>DispatchService]
        E[evaluate<br/>metrics / study]
        W[dashboard.app<br/>KafkaEngine]
    end
    R --> T1 --> B
    S --> T2 --> B
    B --> T3 --> D
    D --> T4 --> B
    T4 -.lockstep.-> R
    B --> T5 --> E
    T3 --> W
    W --> T4
```

In live dashboard mode the dashboard backend (`KafkaEngine`) takes the place of `optimize.service`.
It consumes `dispatch-requests`, runs the same `dispatch()` function and publishes `assignments`.

### 2.4 Two interchangeable execution backends

| Backend | How a run executes | When it is used |
|---|---|---|
| `kafka` | Docker Kafka + Java `BacklogApp` + Java replayer + Python dispatch service, in lockstep | End-to-end demonstration, live dashboard, integration test |
| `inprocess` | `evaluate.simulator.BacklogSimulator`: a line-by-line Python mirror of the Java topology | The 450-run study (about 43 min instead of many hours), unit tests |

The two backends are **proven equivalent**:
- `tests/test_simulator.py` and `BacklogAppTest.java` run one shared scenario with identical expected values.
- `tests/test_kafka_integration.py` runs a real replay through Kafka and compares it with the in-process result.

Any change to backlog semantics must be made on both sides.

### 2.5 One dispatch cycle (sequence)

```mermaid
sequenceDiagram
    participant R as ComplaintReplayer
    participant K as Kafka
    participant B as BacklogApp
    participant D as Dispatch service
    R->>K: REPORT events with ts < boundary b (complaint-events)
    R->>K: TICK at b
    K->>B: REPORTs (joined with nta-equity), TICK
    Note over B: stream time reaches b, punctuator fires
    B->>K: SNAPSHOT (backlog-log) + dispatch request for cycle b
    K->>D: dispatch request
    Note over D: build demand, correct for under-reporting,<br/>solve LP, round to integers
    D->>K: assignment for cycle b
    K->>B: assignment closes the oldest open incidents per NTA
    B->>K: RESOLUTION records (backlog-log)
    K->>R: assignment observed (lockstep), continue with the next cycle
```

### 2.6 Deployment

All components run on one machine:

| Process | Port / resource | Started by |
|---|---|---|
| Kafka 4.1 (KRaft, single node) | `localhost:9092`, Docker container `fair311-kafka` | `docker compose up -d kafka` |
| Java processes | JVMs started from `stream-java/build/install/fair311-stream/bin/fair311-stream(.bat)` | user, `evaluate.kafka_runner`, or `dashboard.engines.KafkaEngine` |
| Python dispatch service | Kafka client only | `uv run python -m optimize.service` |
| Dashboard backend | `http://localhost:8000` (REST + WebSocket `/ws`, serves the built frontend) | `uv run python -m dashboard.app [--offline]` |
| Frontend dev server (optional) | `http://localhost:5173`, proxies `/api`, `/ws`, `/figures` to 8000 | `npm run dev` |

All topics have **one partition**, because one snapshot must cover the whole city and therefore
one Streams task must own all NTA state. Horizontal scaling is not a goal: a full season is
about 280k events.

---

## 3. Data flow end to end

```mermaid
flowchart TD
    A[download_311<br/>heat_311 parquet] --> C[build_nta_equity<br/>spatial join, ACS aggregation,<br/>income quartiles]
    B[NTA polygons + tract equivalency + ACS] --> C
    C --> D[nta_equity table<br/>complaints with nta_code]
    D --> E[incidents.assign_incidents<br/>building key + 3-day gap chaining]
    E --> F[underreporting.estimate<br/>per-NTA p_report<br/>trained on the previous season]
    E --> G[synthetic.generate<br/>semi-synthetic seasons<br/>with known truth]
    D --> H[export_for_stream<br/>complaints_replay_*.jsonl<br/>nta_equity.jsonl, p_report_*.json]
    F --> I[datasets.real / synthetic<br/>RunData]
    G --> I
    H --> J[Java replayer]
    I --> K[run_experiments<br/>450 replays]
    K --> L[results/*.csv, summary.json<br/>figures/*.png]
    I --> M[dashboard.traces<br/>results/demo]
    L --> N[Dashboard Results page]
    M --> O[Dashboard offline playback]
```

**No leakage:**
- On real data, reporting rates used for correction are estimated on the **previous** heating season (2023-24) and applied to the replayed season (2024-25).
- On semi-synthetic data they are estimated on an **independent** synthetic estimation season that shares the same true NTA reporting probabilities.

---

## 4. Low level: data layer (`src/ingest`, `src/common`)

| Module | Key functions | Details |
|---|---|---|
| `common/config.py` | `load_config()`, `data_path(kind, name)`, `secret(name)` | Reads `config.yaml` (every tunable parameter) and `.env` (API keys). `data_path` resolves `raw`, `processed`, `results` and `figures` from the `paths` section. |
| `common/socrata.py` | `SocrataClient` | Paged SoQL requests with an app token and retries. |
| `ingest/download_311.py` | `season_where()`, `download_season()`, `clean()` | Filter `complaint_type='HEAT/HOT WATER' AND agency='HPD'` per heating season (1 Oct – 31 May). Keep the configured columns. Write parquet to `data/processed`. |
| `ingest/build_nta_equity.py` | `load_acs_tracts()`, `aggregate_to_nta()`, `assign_quartiles()`, `join_complaints()` | ACS tract income and tenure are aggregated to the 262 NTAs through the tract→NTA equivalency. Median income is the household-weighted mean of tract medians. Quartiles are formed over residential NTAs above a minimum household count (197 NTAs). Complaints are spatially joined to NTA polygons (about 99% matched). |
| `common/incidents.py` | `building_key()`, `assign_incidents()` | `incident_key` = BBL, else normalised borough+address. Reports from one building ≤ 3 days apart are chained into one **incident**: 514,871 reports → 216,421 incidents over 2023-25. |
| `common/resolutions.py` | `classify_resolution()` | Maps HPD resolution text to outcome classes. Used for motivation and validation only. |
| `common/kafka_admin.py` | `wait()`, `create()`, `reset()` | Creates the five topics (`nta-equity` compacted). `reset` deletes and recreates the run topics between experiments. |
| `ingest/export_for_stream.py` | `export(run)` | Writes `complaints_replay_<dataset>.jsonl` (sorted by `ts_ms`), `nta_equity.jsonl` and `p_report_<dataset>.json` for the Java side. |

**Clock convention:** `ts_ms` is the epoch milliseconds of NYC *local wall-clock time read as UTC*. This aligns cycle boundaries with local midnight and avoids DST gaps.

## 5. Low level: estimation (`src/estimate`)

`underreporting.py`:
- **Input:** an `IncidentCounts` object holding the per-NTA histogram of reports per incident.
- **Pooling:** `pooled_histograms()` adds 30 pseudo-incidents drawn from the NTA's income-quartile histogram (empirical-Bayes shrinkage).

**ZT-Poisson** (`fit_zt_poisson`):
- For each NTA, solve E[N | N ≥ 1] = μ/(1−e^{−μ}) = observed mean (the MLE).
- p̂ = 1 − e^{−μ̂}.

**ZT-NegBin** (`fit_zt_negbin`):
- The dispersion k is shared across NTAs. It is chosen by profile likelihood: a bounded search over log k, with a vectorised golden-section search over each NTA's μ inside it.
- p̂ = 1 − (k/(k+μ̂))^k.
- The code warns when k hits a bound; this is the degenerate case on real data.

**Outputs:**
- `estimate()` returns one row per NTA: `p_report`, the estimated true incidents, and the method.
- `quartile_summary()` aggregates these per income quartile.

`synthetic.py`, `generate(...)`:
- **Real structure:** the 197 NTAs, renter households and the real onset timing.
- **True problem rates:** observed incidents / renter households / p_q.
- **Reporting probabilities** p_q = (0.35, 0.50, 0.65, 0.80) for Q1–Q4, with NTA-level logit noise (sd 0.3).
- **Report counts** for each incident are drawn from a Poisson, NegBin (k = 1.5) or hurdle process calibrated so P(N ≥ 1) = p_i.
- **Output:** a `SyntheticData` object with reports, which the estimator and dispatcher see, and truth, which only the metrics see.

`validate.py` runs 20 replicates per scenario and writes `results/estimator_validation*.csv` and `figures/estimator_validation.png`.

## 6. Low level: streaming layer (`stream-java/`, package `com.fair311`)

| Class | Role |
|---|---|
| `Main`, `CliArgs` | One launcher, three subcommands: `seed`, `backlog`, `replay`. |
| `replay.ComplaintReplayer` | Reads the JSONL file and sends `REPORT` events in `ts_ms` order. Inserts a `TICK` at every cycle boundary before the first event at or after it, and an `END` at the end. With `--lockstep`, it blocks after each TICK until an assignment for that cycle has arrived for **every** run in `--run-ids`. With `--speedup`, it paces events in wall-clock time. |
| `replay.EquitySeeder` | Publishes the NTA equity rows to the compacted `nta-equity` topic. |
| `backlog.BacklogApp` | Builds and starts the Kafka Streams topology. `application.id = fair311-backlog-<run_id>`. `--reset` calls `KafkaStreams.cleanUp()`. |
| `backlog.BacklogProcessor` | The stateful processor (below). |
| `backlog.NtaState` | Per-NTA state, stored as JSON in the RocksDB `backlog-store`. |
| `model.*` | Java records for every message: `ComplaintEvent`, `NtaEquity`, `DispatchRequest`, `NtaSnapshot`, `Assignment`, `BacklogLogEntry`. `@JsonInclude(NON_NULL)`: absent fields are omitted, never `null`. |
| `serde.Json`, `serde.JsonSerde` | Jackson serdes. |

### 6.1 Topology

```mermaid
flowchart TD
    CE[(complaint-events)] --> SPLIT{event_type}
    SPLIT -- REPORT --> J[leftJoin GlobalKTable<br/>nta-equity-store]
    SPLIT -- TICK / END --> C[to Control]
    EQ[(nta-equity)] --> GT[GlobalKTable]
    GT -.-> J
    AS[(assignments)] --> A[to Assigned]
    J --> M[merge]
    C --> M
    A --> M
    M --> P["BacklogProcessor<br/>state: backlog-store (RocksDB)<br/>punctuator: STREAM_TIME every 4 h"]
    P --> BL[(backlog-log: SNAPSHOT + RESOLUTION)]
    P --> F{SNAPSHOT only} --> DR[(dispatch-requests)]
```

### 6.2 State (`backlog-store`, key = NTA code)

- `open`: an insertion-ordered map from building `incident_key` to the timestamps of its open reports. A repeat report joins the open incident. A report after the incident closed opens a new one.
- `arrivals`: report timestamps in the last 7 days of event time, pruned at each snapshot.
- `income_quartile` and `renter_households`, copied from the equity join.

### 6.3 Processing rules

| Input | Effect |
|---|---|
| REPORT | Add the report to its NTA's state. |
| TICK / END | Nothing except advancing stream time. |
| Assignment (matching `run_id`) | For each allocation, close the `reactive` oldest open incidents and emit one RESOLUTION per incident with the timestamps of the reports it closed. |
| Punctuator at boundary *b* | Emit one SNAPSHOT listing every NTA with open backlog: open incidents and reports, ages at *b* (oldest first), and arrivals in the last 24 h and 7 d. |

### 6.4 Determinism and late events

These rules are covered by `BacklogTopologyTest`:
- Punctuations are aligned to multiples of the cycle since the epoch.
- The TICK guarantees one snapshot per cycle even in quiet periods.
- In lockstep, snapshot *b* contains exactly the reports with `ts < b` and the assignments of earlier cycles. Runs are therefore reproducible bit for bit.
- A **late report** (event time before the last boundary) joins the backlog with its own timestamp. Emitted snapshots are never revised.
- A report at exactly a boundary belongs to the next cycle.
- A late assignment still closes the oldest incidents.
- A duplicate TICK emits nothing.

### 6.5 Several loops on one stream

The dashboard's side-by-side mode starts two `BacklogApp`s with different `run_id`s, each with its
own `application.id` and state, both consuming the same `complaint-events`. The replayer, run with
`--run-ids A,B --lockstep`, waits for both assignments before the next cycle.

## 7. Low level: optimization (`src/optimize`)

`dispatch_lp.py`:
1. `build_demand(request, params, p_report)` turns each NTA in the snapshot into an `NtaDemand` with the following fields:
   - open incidents *o_i*
   - mean age *a_i* (days)
   - weight *w_i = (1 + a_i)^γ*
   - quartile *q(i)*
   - hidden backlog *h_i = o_i (1 − p_i)/p_i* when demand is corrected, else 0
2. `solve_lp(demands, params)` builds the PuLP model and solves it with HiGHS (CBC as fallback, 10 s time limit). The model:
   - **Variables:** reactive *x_i ∈ [0, o_i]* and proactive *y_i ∈ [0, h_i]*.
   - **Objective:** max Σ w_i (x_i + η y_i).
   - **Capacity:** Σ (x_i + y_i) ≤ M = K·C.
   - **`fair_lp`:** pairwise quartile constraints (1+ε) D_r S_q ≥ D_q S_r. Here S_q is the problems served in quartile q and D_q its total demand, reported plus hidden.
   - **`maxmin_lp`:** two stages. First maximise t subject to S_q ≥ t D_q. Then fix t ≥ t* − 1e-7 and maximise the efficiency objective.
3. `round_allocation(values, upper, budget)` is a largest-remainder rounding that respects each NTA's bounds and the capacity: *x* first, then *y* with the remaining budget.
4. `solve_fcfs(request, capacity)` needs no LP: it serves the *M* oldest open incidents city-wide.
5. `dispatch(request, params, p_report)` is the single entry point. It returns an assignment message that conforms to `schemas/assignment.schema.json`, including solver status and objective.

`service.py`, `DispatchService`:
- It is a confluent-kafka consumer of `dispatch-requests` and a producer of `assignments`.
- It filters requests by `run_id`.
- It writes the assignment with the request's `cycle_ts_ms` as the record timestamp.

## 8. Low level: evaluation and study (`src/evaluate`)

| Module | Responsibility |
|---|---|
| `datasets.py` | `RunData` holds the reports, equity, `p_report`, season bounds, the optional truth and the metric window. `real(cfg)` and `synthetic(cfg, seed)` build runs. `window()` and `fixed_windows()` cut 4-week windows with a 7-day warm-up and a 7-day drain. |
| `simulator.py` | `BacklogSimulator` and `simulate(events, policy, run_id, cycle_ms)` mirror `BacklogApp` + replayer + service in lockstep. Output is a `SimLog` with snapshots, assignments and resolutions. |
| `kafka_runner.py` | Runs the same replay through the real stack. Resets topics, starts the JVMs, collects `backlog-log`. `stop_process()` kills the whole process tree, which is needed on Windows. |
| `metrics.py` | `compute(run, log, capacity, hit_rate, seed, sla_hours)` returns a `RunMetrics(run, quartile, nta)` object, using only reports and incidents created inside the metric window. Metrics: report waits (mean, median, p90); SLA failure share; worst quartile, gap and ratio; Gini of NTA mean waits; utilisation; and, on semi-synthetic data, `true_resolution()`, which simulates proactive hits with probability η. `failure_series()` gives the per-cycle overdue backlog. |
| `stats.py` | `bootstrap_ci` (percentile, 10,000 resamples). `wilcoxon_p` (paired, two-sided). `holm`. `summarise()` builds the long table of mean, CI, sd and n. `paired_vs_baseline()` builds the per-policy difference vs B with CI, wins/losses, Wilcoxon p and Holm p. |
| `run_experiments.py` | `PolicySpec` and `policy_grid()` define the 12 policies. `Setting` (inspectors, cycle hours) and `Task` describe a run. `build_tasks()` expands to 450 tasks: main study plus sensitivity. `run_all()` runs them in a `ProcessPoolExecutor` (3 workers, seasons cached per worker). `analyse()`, `write_tables()` and `headline()` produce the outputs. CLI flags: `--backend`, `--only`, `--quick`, `--workers`, `--plot-only`. |
| `figures.py` | Six study figures at 300 dpi: price of fairness, quartile bars, before/after map, failure time series, ablation, sensitivity. |

## 9. Low level: dashboard (`src/dashboard`, `frontend/`)

### 9.1 Backend

| Module | Details |
|---|---|
| `app.py` | `create_app(force_offline, demo_dir)`. REST: `GET /api/status`, `/api/options`, `/api/geo` (simplified NTA GeoJSON), `/api/results` (summary.json, main tables, figure list). Session control: `POST /api/session` (start), `/api/session/speed`, `/api/session/{pause, resume, reset}`. **WebSocket `/ws`** pushes state and frames. Serves `figures/` and the built frontend. |
| `engines.py` | `SessionState` (mode, dataset, sides, speed, status). The `Engine` base class runs a background thread with pause, resume, speed and stop. **`OfflineEngine`** plays the precomputed `results/demo/<dataset>/<policy>.json`. **`KafkaEngine`** resets topics, exports the demo week, seeds equity, starts one `BacklogApp` per side and runs the replayer with `--run-ids` in lockstep. It acts as the dispatch service itself, so holding back an assignment *is* the pause. `kafka_available()` decides the mode when the backend is not forced offline. |
| `frames.py` | `FrameBuilder` turns each (request, assignment, baseline assignment) into a frame. A frame holds, per NTA, `[open, oldest_h, over_sla, inspections, open_per_1k_renters]`, plus per-quartile service and the coverage gap. `explain()` writes the one-line decision log entry by comparing the policy's allocation with what B would do on the *same* snapshot, e.g. "vs efficiency-only: Q1 +62 … coverage gap 0.10 → 0.00". |
| `traces.py` | Precomputes the demo week (13–20 Jan 2025) for 10 policies × 2 datasets, about 43 frames each, plus a simplified GeoJSON. |

### 9.2 Frontend (React 18 + TypeScript + Vite + react-leaflet)

| Component | Role |
|---|---|
| `App.tsx` | Tabs: Live replay / Side-by-side / Results. Holds the WebSocket and session state. |
| `Controls.tsx` | Dataset, policy, ε slider, speed, Start / Pause / Resume / Reset. |
| `MapView.tsx` | NTA polygons coloured by open backlog per 1,000 renter households, with tooltips. No tile layer, so it works offline. |
| `FairnessPanel.tsx` | Live per-quartile service bars and the coverage gap. |
| `DecisionLog.tsx` | The one-line explanation for each cycle. |
| `ResultsPage.tsx` | Headline cards, main tables (switchable between datasets) and study figures. |
| `api.ts` | Typed REST and WebSocket client. |

## 10. Contracts and testing architecture

```mermaid
flowchart LR
    SC[schemas/*.schema.json] --> PY[tests/test_contracts.py<br/>jsonschema]
    SC --> JV[SchemaContractTest +<br/>BacklogTopologyTest<br/>networknt]
    SIM[tests/test_simulator.py] <-. same scenario, same expected values .-> BAT[BacklogAppTest.java]
    KI[tests/test_kafka_integration.py] -->|Kafka vs in-process| EQ{identical?}
```

| Layer | Python tests | Java tests |
|---|---|---|
| Optimizer | `test_dispatch_lp.py`, `test_lp_optimum.py` (hand-solved optima), `test_properties.py` (hypothesis: capacity, bounds, non-negativity) | – |
| Stream semantics | `test_simulator.py`, `test_properties.py` (conservation: open + resolved = reported) | `BacklogAppTest`, `BacklogTopologyTest` (TopologyTestDriver: windows, join, punctuation, late events) |
| Contracts | `test_contracts.py` | `SchemaContractTest`, `JsonContractTest` |
| Statistics / metrics | `test_metrics_stats.py` (bootstrap, Wilcoxon, Holm, Gini, replay determinism) | – |
| Validation | `test_validation.py` (estimator recovery, reconstruction vs HPD, fairness sanity) | – |
| API | `test_api.py` (REST + WebSocket with TestClient) | – |
| Integration | `test_kafka_integration.py` (marker `kafka`, skipped without a broker) | – |

`tools/test_report.py` runs both suites with coverage (pytest-cov, JaCoCo). It writes JUnit XML,
coverage HTML and a summary to `tests/reports/`, and the test table to `docs/TEST_REPORT.md`.

## 11. Configuration

Every tunable value lives in `config.yaml`. The code has no magic numbers.

| Section | Contents |
|---|---|
| `paths` | Data folders. |
| `complaints` | Seasons and columns. |
| `equity` | Quartiles and the minimum household count. |
| `stream` | Bootstrap servers, topics, `cycle_hours = 4`. |
| `estimate` | Incident gap, pooling, bounds, estimator per dataset. |
| `dispatch` | K = 35, C = 4, ε, γ, η = 0.5, solver limit. |
| `synthetic` | Reporting probabilities and scenarios. |
| `experiments` | SLA of 72 h, windows, seeds, bootstrap, baseline, workers. |
| `sensitivity` | K and cycle grids. |
| `demo` | Demo week. |

Secrets (`CENSUS_API_KEY`, `SOCRATA_APP_TOKEN`) are read only from `.env`, which is never committed.

## 12. Design decisions and their reasons

| Decision | Reason |
|---|---|
| Event time with TICK records and lockstep | Reproducible experiments on a streaming system. Without lockstep, the replay speed would decide how stale each snapshot is. |
| One partition per topic | The dispatch decision is city-wide, so one task must see all NTAs. |
| LP relaxation + rounding instead of an ILP | Solves in milliseconds per cycle. Rounding error is at most one inspection per NTA per cycle. |
| Fairness as a ratio of service to demand per quartile | By Little's law it bounds the ratio of expected waits, and it stays linear. |
| Proactive inspections as decision variables | Hidden problems cannot be served by waiting for complaints. The only lever is to look for them. |
| In-process mirror with parity tests | 450 replays through Kafka would take many hours. Parity tests keep the mirror honest. |
| Offline demo traces | The presentation must not depend on Docker. |
| JSON Schemas as the contract | Two languages share one machine-checked definition of every message. |
