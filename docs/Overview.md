# Project overview: bias-aware fair dispatch of housing inspectors

## 1. Problem statement

In New York City, a building without heat or hot water in winter is a housing-code violation. Tenants
report it to **311**. The city's housing agency, **HPD** (Department of Housing Preservation and
Development), then sends inspectors. Each winter brings about 250,000–300,000 such complaints, and
inspectors are limited.

A dispatcher that sends inspectors **where complaints are** has a hidden flaw. Complaints measure how
often people *report* problems, not how many problems there are. Reporting depends on trust in
government, language, knowing that 311 exists, fear of the landlord, and time. If some neighbourhoods
report less, a complaint-driven system under-serves exactly those neighbourhoods, and nobody sees it
in the data.

**The question this project answers:**

> Can we dispatch inspectors so that service is fair across income groups, *after correcting for the
> fact that some neighbourhoods report fewer of their problems*, and what does that fairness cost in
> waiting time?

We study fairness between **income quartiles of neighbourhoods**. The neighbourhood units are NYC's
262 Neighbourhood Tabulation Areas (NTAs), of which 197 are residential and have an income quartile.
Q1 is the lowest-income quartile.

## 2. Data used

| Data | Source | Use |
|---|---|---|
| 311 Service Requests, `HEAT/HOT WATER` handled by HPD, heating seasons 2023-24 and 2024-25 (1 Oct – 31 May) | NYC Open Data, Socrata `erm2-nwe9` | The complaint stream we replay: about 515k reports, grouped into about 216k building-level incidents |
| 2020 NTA boundaries | NYC Open Data `9nt8-h7nd` | Neighbourhood polygons; complaints are spatially joined to them |
| 2020 census tract → NTA equivalency | NYC Open Data `hm78-6dwm` | Aggregating census data to NTAs |
| ACS 2020–2024 5-year: median household income (B19013), tenure (B25003) | US Census API | Income quartiles and renter households per NTA |
| Semi-synthetic seasons | generated (`src/estimate/synthetic.py`) | Real timing and geography, but with *known* true problems and *known* reporting probabilities. They let us measure what real data cannot show. |

## 3. Features of the built system

1. **Data pipeline.** Downloads the data and joins complaints to neighbourhoods. Builds the income
   quartiles. Groups repeat calls about the same building into one incident.
2. **Under-reporting estimator.** Estimates, for each neighbourhood, the probability that a heating
   problem is reported at all. It uses the pattern of *repeat* reports per incident, fitted with
   zero-truncated Poisson and negative-binomial models. This gives a corrected estimate of how many
   problems exist.
3. **Streaming backbone (Java 21 + Kafka Streams).** Replays complaints in event-time order. Keeps a
   live backlog per neighbourhood. Asks the optimizer for a decision every 4-hour cycle, applies the
   decision, and logs every resolved complaint.
4. **Fair dispatch optimizer (Python LP).** Each cycle it solves a linear program that allocates
   inspections across neighbourhoods. It can do three things:
   - serve the most urgent backlog (efficiency);
   - bound the gap in service between income quartiles (fairness, with a tunable slack ε);
   - send *proactive* inspections to neighbourhoods estimated to under-report.
5. **Policy study.** Compares 12 policies across 8 real 4-week windows and 10 semi-synthetic seeds,
   450 replays in total. It reports bootstrap confidence intervals, paired significance tests, an
   ablation and a sensitivity analysis.
6. **Interactive dashboard (FastAPI + React + Leaflet).** A live city map with a policy selector, an
   ε slider, speed control, a live fairness panel, a decision log that explains each cycle in one
   line, side-by-side comparison of two policies, and a results page. It runs on live Kafka, or in
   an **offline demo mode** that needs no Docker.
7. **Test suite.** 100 automated tests: verification, validation and integration, in both languages.
   A generated test report covers them all.

## 4. Tools and technologies

| Area | Tools |
|---|---|
| Languages | Python 3.12+, Java 21, TypeScript 5 |
| Streaming | Apache Kafka 4.1 (KRaft, Docker), Kafka Streams, TopologyTestDriver |
| Optimization | PuLP with the HiGHS solver (CBC as fallback) |
| Data / statistics | pandas, numpy, scipy, geopandas, shapely, matplotlib |
| Web | FastAPI, uvicorn, WebSockets, React 18, Vite, react-leaflet |
| Contracts | JSON Schema (draft 2020-12): `jsonschema` in Python, networknt in Java |
| Testing | pytest, hypothesis (property-based), pytest-cov, JUnit 5, JaCoCo |
| Tooling | uv (Python env), Gradle, npm, ruff, mypy, Docker Compose |

## 5. How it solves the problem

The system attacks the problem in three steps.

**Step 1: Make the invisible visible (estimation).**
- A heating outage in a building often triggers several calls. How many calls an incident
  receives tells us how likely it is to receive *zero* calls.
- Fitting a zero-truncated count model to each neighbourhood's repeat-call pattern gives its
  reporting probability *p*.
- From each neighbourhood's *o* known open incidents, we estimate about *o(1 − p)/p* hidden
  ones.

**Step 2: Make dispatch fair on the corrected numbers (optimization).** Every 4 hours, the LP:
- maximises the number of problems resolved, weighted by how long they have waited;
- respects the inspector capacity (35 inspectors × 4 inspections);
- requires that no income quartile receives a service ratio (problems served ÷ problems that
  exist) more than (1 + ε) times worse than another quartile. By Little's law, this bounds
  the ratio of expected waits.

Because the demand includes estimated hidden problems, a neighbourhood that under-reports gets
more inspections, including *proactive* inspections that look for unreported problems.

**Step 3: Measure honestly (evaluation).**
- Every policy is replayed on the same complaints.
- On real data we measure waits and SLA failures (reports waiting more than 72 h).
- On semi-synthetic data we also measure what really matters and is normally invisible: the
  share of *true* problems that were never inspected.

## 6. Basic flow of working

```mermaid
flowchart LR
    A[311 complaints<br/>+ census + NTA maps] --> B[Join to neighbourhoods,<br/>income quartiles,<br/>group into incidents]
    B --> C[Estimate reporting<br/>probability per NTA]
    B --> D[Replay complaints<br/>in time order<br/>Java → Kafka]
    D --> E[Kafka Streams:<br/>backlog per NTA,<br/>snapshot every 4 h]
    E --> F[Python LP:<br/>correct demand,<br/>fair allocation]
    C --> F
    F -->|assignments| E
    E --> G[Resolutions log]
    G --> H[Metrics, statistics,<br/>figures, dashboard]
```

1. Complaints are replayed in the order they happened.
2. Kafka Streams adds each complaint to its neighbourhood's backlog.
3. At every 4-hour boundary, the stream emits a snapshot of all open backlogs.
4. The optimizer corrects the backlog for under-reporting, solves the fair LP and publishes an
   assignment: inspections per neighbourhood.
5. The stream closes the oldest open incidents accordingly, and logs which complaints were resolved
   and when.
6. The replayer waits for each cycle's assignment before continuing (*lockstep*), so every run is
   exactly reproducible.
7. The evaluation turns the log into waiting times and failures per income quartile.

## 7. Verification and validation

The report is in [TEST_REPORT.md](TEST_REPORT.md), and the raw outputs are in `tests/reports/`.
**All 100 tests pass:** 77 Python and 23 Java. Line coverage is 58% for the Python sources and 47%
for Java.

**Verification: is the system built right?** (95 tests)
- The LP finds hand-computed optima on toy problems.
- Property-based tests (hypothesis) check, on random inputs:
  - capacity is never exceeded;
  - allocations stay within bounds and are non-negative;
  - every complaint is either open or resolved, never lost.
- Kafka Streams topology tests (TopologyTestDriver) cover:
  - one snapshot per cycle, including empty cycles;
  - the equity join;
  - sliding arrival windows;
  - late and out-of-order reports and assignments;
  - determinism.
- Every message on every topic validates against a shared JSON Schema, checked in both Python and
  Java.
- The Python simulator and the Java topology produce identical results on a shared scenario.
- The API and WebSocket endpoints are tested.

**Validation: is it the right system?** (4 tests)
- *Estimator recovery.* On semi-synthetic data with known reporting rates, the estimator recovers
  the true number of problems per quartile with bias below 0.6%. Raw counts are off by −65% (Q1)
  to −21% (Q4).
- *Realism.* With 35 inspectors, the simulated first-come-first-served dispatch gives a median wait
  of 37.8 h, against 42.0 h in HPD's real closing times (−10%).
- *Fairness sanity.* A fair policy reduces the quartile gap it targets.

**Integration** (1 test): a real replay through Docker Kafka + Java + the Python service gives
exactly the same resolutions as the in-process simulator.

## 8. Results

The full numbers are in [Results.md](Results.md) and [results/RESULTS.md](../results/RESULTS.md).
The comparison baseline is an **efficiency-only optimizer (B)**, our model of current practice.
HPD's actual dispatch decisions are not public, so we do not claim to beat HPD.

| Finding | Number |
|---|---|
| When reporting is biased against low-income areas (semi-synthetic), the worst-off quartile's share of true problems never inspected | **75.4% → 67.7%** (B → fair + corrected, ε = 0.1; better in 10/10 seeds) |
| Gap between best and worst quartile in unresolved true problems | **35.1 → 20.7 percentage points** (−41%) |
| Fairness constraints *without* the correction | gap barely moves (35.1 → 33.7 pp): **the correction is what matters** |
| The price | 52% of proactive inspections find nothing; high-income quartiles' reported complaints wait longer (worst-quartile SLA failures 36.7% → 40.5%) |
| On real 2024-25 complaints | all optimised policies within about 1 pp of each other (SLA failures 18.4% → 17.8%); low-income areas already report **3.3× more** per renter household |
| What dominates on real data | capacity: worst-quartile SLA failures are about 42% with 25 inspectors and about 6% with 45 |

## 9. Conclusion

- **The system works as an end-to-end platform.** Real complaints flow through a reproducible
  streaming pipeline. A fair optimizer makes every decision, and every result is backed by
  replicated experiments and a fully passing test suite.
- **The method works when its premise holds.** If neighbourhoods under-report unequally, correcting
  for it before applying fairness constraints cuts the income gap in unresolved heating problems
  by about 40%.
- **Fairness on raw complaints alone cannot do this.** It equalises service only for the problems
  people already report.
- **The improvement has explicit, measurable costs.** Wasted proactive visits rise, and service to
  well-reporting areas gets worse. The ε knob lets a decision-maker choose the trade-off.
- **The premise does not hold for NYC heat complaints in 2024-25.** Low-income neighbourhoods report
  *more*, and dispatch policy matters far less than the number of inspectors.
- **The contribution is therefore twofold:**
  1. a validated, reusable method and platform for bias-aware fair dispatch;
  2. evidence that the under-reporting must be measured before correcting for it.

The natural next steps are:
- apply the method to complaint types where under-reporting is documented;
- improve the estimator with building size (PLUTO);
- calibrate the proactive-inspection model against real canvassing data.
