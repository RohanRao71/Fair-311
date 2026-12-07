# Policy experiments (2024-25 season)

Run with `make experiments` (in-process backend) or `make experiments BACKEND=kafka`. The
Kafka backend has not been run yet: no Docker on the development machine. Raw results:
`reports/experiments/{run_metrics,quartile_metrics}.csv`. Figures:
`reports/figures/{price_of_fairness,value_of_correction}.png`.

Setup: 4-hour cycles and 35 inspectors × 4 inspections = 140 per cycle. FCFS then
reproduces HPD's observed 37 h median wait on the real season. Corrected demand uses
reporting rates estimated on a *different* season: 2023-24 (ZT-Poisson) for real data, and
an independent synthetic season (ZT-NegBin) for semi-synthetic data. Semi-synthetic data
uses the NB reporting process with p_q = (0.35, 0.50, 0.65, 0.80). Proactive inspections find
a hidden incident with probability 0.5.

## Real data

| Policy | Mean wait (h) | p90 (h) | Worst/best quartile wait | Gini (NTA waits) | Utilisation |
|---|---|---|---|---|---|
| FCFS | 48.3 | 114 | 1.02 | 0.075 | 0.75 |
| Efficiency LP | 51.4 | 131 | 1.05 | 0.070 | 0.75 |
| Fair LP raw, ε = 0 / 0.1 / 0.25 / 0.5 | 50.2–50.3 | 125–126 | 1.02–1.07 | 0.084–0.088 | 0.75 |
| Max-min LP raw | 50.1 | 125 | 1.02 | 0.088 | 0.75 |
| Fair LP corrected, ε = 0 / 0.1 / 0.25 / 0.5 | 50.0–50.4 | 125–126 | 1.03–1.11 | 0.082–0.091 | 0.75 |

**Reading.** At realistic capacity, quartile waits are already nearly equal under every
policy (ratio ≤ 1.11). The fairness constraints barely bind. FCFS is the most efficient
because it serves strictly oldest-first, while the LPs weight NTA *mean* age. Corrected and
raw demand behave alike because ZT-Poisson estimates similar reporting rates in all
quartiles (0.76–0.85).

## Semi-synthetic data (true incidents known)

Share of **true** incidents never inspected before they ended, by quartile:

| Policy | Q1 | Q2 | Q3 | Q4 | All |
|---|---|---|---|---|---|
| FCFS | 74.2% | 64.0% | 52.0% | 39.6% | 66.3% |
| Efficiency LP | 75.5% | 65.0% | 53.4% | 40.0% | 67.4% |
| Fair LP raw ε = 0.1 | 74.6% | 64.7% | 53.2% | 40.6% | 66.9% |
| Fair LP corrected ε = 0 | **67.2%** | 61.5% | 54.8% | 47.2% | **62.7%** |
| Fair LP corrected ε = 0.1 | 67.6% | 61.8% | 54.3% | 46.8% | 62.9% |
| Fair LP corrected ε = 0.5 | 68.8% | 61.8% | 52.6% | 44.2% | 63.2% |

Mean wait of *reported* complaints (hours), by quartile:

| Policy | Q1 | Q2 | Q3 | Q4 |
|---|---|---|---|---|
| FCFS | 46.8 | 43.5 | 41.7 | 39.0 |
| Fair LP raw ε = 0.1 | 54.2 | 51.3 | 50.8 | 47.4 |
| Fair LP corrected ε = 0.1 | 40.6 | 49.7 | 60.2 | 72.4 |

**Reading.**
* Fairness on raw demand does nothing for true outcomes. Raw-demand fairness equalises
  service relative to *reported* backlog, which is exactly what under-reporting distorts.
* Correction reduces unresolved true problems in Q1 by 7 points (74.6% → 67.6%) and
  city-wide by 4 points. It does this by routing reactive capacity to low-reporting NTAs and
  spending about 19k inspections a season on proactive canvassing, which finds about 9k
  hidden incidents.
* The cost is borne by high-reporting areas. Q4 reported complaints wait 72 h instead of
  47 h, and the Q4 true-unresolved share rises 6 points. The worst/best *reported*-wait ratio
  rises to 1.8–1.9 (price-of-fairness figure). That is intended: the corrected constraint
  equalises service relative to estimated *true* demand, not to reports. ε trades the two off.
* Max-min on corrected demand behaves like fair LP with ε = 0.

## Caveats

* The benefit of correction depends on the estimator being right. On real data ZT-NegBin is
  not identified (docs/estimator.md). The hurdle scenario shows that a wrong count model
  removes most of the benefit.
* The proactive model (hit rate 0.5, hidden stock proportional to reported stock) is an
  assumption with no empirical calibration.
* One synthetic replicate per policy. Differences under 1 point should not be read as real.
