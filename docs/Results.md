# Results: how the system compares with existing approaches, and why it works

This document interprets the results of the replicated policy study. It covers what our system
(**D: fair dispatch on demand corrected for under-reporting**) achieves compared with the existing
ways of dispatching inspectors from complaints. It also covers why D achieves it and where the
advantage stops.

- The full tables with every metric are in [results/RESULTS.md](../results/RESULTS.md) and `results/*.csv`.
- To reproduce everything, run `uv run python -m evaluate.run_experiments`.

---

## 1. What "existing systems" means here, and what we can and cannot claim

HPD's real dispatch rules and decisions are not public, so **we cannot compare against HPD's real
operations, and we do not claim to beat them.** Instead, we compare against the **existing
approaches** that a complaint-driven agency can use. Each one is implemented faithfully and replayed
on exactly the same complaints, capacity and simulator:

| Label | Existing approach | Represents |
|---|---|---|
| **A** | **First-come-first-served (FCFS)** | The default queue discipline of complaint systems: oldest complaint first, no optimisation |
| **B** | **Efficiency-only optimizer** (LP maximising urgency-weighted complaints served) | Data-driven dispatch as practised today: optimise on reported complaints. **This is our primary baseline.** |
| **C** | **Fairness-constrained optimizer on observed complaints** | The standard "fair allocation" approach in the literature: equalise service across groups, using the data as observed |
| **D** | **Ours: fairness-constrained optimizer on demand corrected for under-reporting**, with proactive inspections | — |

For the **estimation** step, we compare our zero-truncated repeat-report estimator with the two
existing ways of treating complaint counts:
- take them at face value (**raw counts**);
- **normalise** complaint rates per income group (*quartile normalisation*).

**Two test beds:**
1. **Real complaints.** Every 2024-25 heating-season complaint, split into 8 fixed 4-week windows.
2. **Semi-synthetic seasons.** 10 seeds with the real timing and geography. The true number of problems
   and each neighbourhood's reporting probability are **known**. Q1 reports 35% of problems, Q4 reports 80%.
   This is the only way to measure "problems that nobody reported", which is the quantity the
   system is designed to improve.

Unless stated otherwise:
- D uses ε = 0.1;
- capacity is 35 inspectors × 4 inspections per 4 h cycle;
- SLA = 72 h;
- numbers are means with 95% bootstrap CIs;
- "p" is a paired Wilcoxon test vs B, Holm-corrected across 11 policies.

---

## 2. Comparison 1: finding the problems (estimation)

**Bias in the estimated number of true problems per income quartile.** The data is semi-synthetic
with known truth: 20 replicates, negative-binomial reporting process
(`results/estimator_validation.csv`).

| Approach | Q1 (lowest income) | Q2 | Q3 | Q4 (highest income) | Error pattern |
|---|---|---|---|---|---|
| Raw complaint counts (existing) | **−65%** | −52% | −37% | −21% | Misses most problems exactly where reporting is lowest |
| Quartile-normalised rates (existing) | **−76%** | −50% | −35% | **+53%** | Wrongly assumes equal need everywhere; over-corrects the rich and under-counts the poor |
| **Repeat-report estimator (ours, ZT-NegBin)** | **0%** | **0%** | **0%** | **0%** | Unbiased in every quartile; NTA-level error 4–5% |

**Why this matters.** Any dispatcher that uses raw counts inherits a 3:1 disparity in how much of
the problem it can see (−65% vs −21%). Normalisation does not fix this. It replaces a known bias
with an assumption (equal need) that is false whenever poorer areas really have more problems. Our
estimator uses information the agency already has, namely how many times each incident is reported,
to recover the reporting rate itself. When the count model is right, this works. §7 covers when it
is wrong.

---

## 3. Comparison 2: serving the problems (dispatch, semi-synthetic, truth known)

### 3.1 Headline table

| Metric (semi-synthetic, 10 seeds) | A. FCFS | **B. Efficiency-only (baseline)** | C. Fair, observed | **D. Ours** | D vs B |
|---|---|---|---|---|---|
| **Worst-quartile share of true problems never inspected in time** | 74.2% | 75.4% | 74.6% | **67.7%** | **−7.7 pp** [−7.8, −7.6], 10/10 seeds, p = 0.023 |
| **Gap between best and worst quartile (true problems)** | 34.3 pp | 35.1 pp | 33.7 pp | **20.7 pp** | **−41%**, 10/10, p = 0.023 |
| **True problems inspected in time, whole city, per season** | 84,500 | 81,700 | 82,800 | **92,900** | **+11,300 (+14%)**, 10/10, p = 0.023 |
| All true problems never inspected in time | 66.3% | 67.4% | 66.9% | **62.9%** | −4.5 pp |
| Lowest-income quartile (Q1): mean wait of its reported complaints | 47.2 h | 63.8 h | 54.7 h | **40.9 h** | −22.9 h |
| Q1: reported complaints waiting more than 72 h | 29.2% | 36.7% | 32.5% | **22.6%** | −14.1 pp |
| Mean wait, all reported complaints | **43.5 h** | 57.3 h | 51.8 h | 54.7 h | −4.6% |
| Inspector utilisation | 72.0% | 72.1% | 72.0% | 80.8% | +8.7 pp |

(Q1 means and the city-wide counts come from `quartile_summary.csv` and `runs.csv`; 250,640 true
problems per seed.)

### 3.2 Why D is better

**1. It is the only approach that reaches problems nobody reported.**
- A, B and C can only act on complaints, so the 65% of Q1's problems that are never reported are
  invisible to them.
- D estimates those hidden problems and uses proactive inspections to find them: about 19,000
  proactive inspections per season, which find about 9,100 problems.
- C shows that fairness alone is not enough. Equalising service on *observed* complaints moves the
  true-problem gap only from 35.1 to 33.7 pp, while D moves it to 20.7.
- **The ablation result:** at every ε, turning the correction on cuts the worst-quartile
  true-unresolved share by 5.6–7.4 pp compared with the same LP without it (`figures/value_of_correction.png`).

**2. It is fairer *and* finds more problems in total.**
- Fairness is usually expected to cost efficiency. Here D inspects 11,300 **more** true problems in
  time than B, and 8,400 more than FCFS, with the same inspectors. So it does not merely redistribute
  a fixed amount of service.
- The reason is that most proactive inspections use capacity that the complaint-driven policies leave
  **idle**. When the reported backlog is cleared, B's inspectors have nothing to do (utilisation 72%).
  D sends them to look for hidden problems (utilisation 81%), while its reactive inspections fall by
  only 0.8% (147.3k → 146.0k).

**3. The lowest-income residents are also served faster when they do complain.**
- The fairness constraint counts Q1's hidden demand.
- It therefore routes more reactive inspections to Q1 as well.
- As a result, Q1's mean wait falls from 63.8 h to 40.9 h, and its 72 h SLA failures fall from 36.7% to 22.6%.

**4. The trade-off is controllable.** ε sets how strictly the fairness constraint binds
(`figures/price_of_fairness.png`):

| ε | Gap in true problems | Mean wait vs B | Reported-SLA gap |
|---|---|---|---|
| 0 (strict) | 19.6 pp | −3.0% | 20.8 pp |
| 0.1 | 20.7 pp | −4.6% | 17.9 pp |
| 0.25 | 22.2 pp | −6.2% | 14.1 pp |
| 0.5 | 24.5 pp | −7.8% | 8.4 pp |

All four settings beat every existing approach on the true-problem gap (A 34.3, B 35.1, C 33.7 pp).

**5. The advantage is robust to capacity and cycle length.** Worst-quartile true problems unresolved,
B → D (`figures/sensitivity.png`, 5 seeds):

| Inspectors | 25 | 30 | 35 | 40 | 45 |
|---|---|---|---|---|---|
| B (efficiency-only) | 90.7% | 83.1% | 75.4% | 71.5% | 69.8% |
| **D (ours)** | **86.8%** | **76.5%** | **67.7%** | **63.3%** | **60.0%** |
| Improvement | −3.9 pp | −6.6 pp | −7.7 pp | −8.2 pp | −9.8 pp |

The advantage grows with capacity, because spare capacity is what proactive search uses. Cycle
length (2, 4 or 8 h) changes D's result by less than 1 pp.

### 3.3 What D costs (reported honestly)

| Cost | B | D | Comment |
|---|---|---|---|
| Proactive inspections that find nothing | – | 52% | Follows from the assumed 50% hit rate; a real canvassing hit rate is unknown |
| Highest-income quartile (Q4): mean wait of reported complaints | 49.7 h | 72.2 h | Capacity is moved from the best-reporting quartile to the worst |
| Worst-quartile SLA failures of *reported* complaints | 36.7% (Q1) | 40.5% (Q4) | The worst-off group changes from Q1 to Q4 |
| Gini of neighbourhood mean waits | 0.074 | 0.139 | Waits for *reported* complaints become less equal |
| Mean wait vs FCFS | | +11.2 h | FCFS remains the fastest policy for reported complaints; it is just blind to unreported ones |

**D therefore trades equality of service on reported complaints for equality of service on true
problems.** A complaint-only metric would score D as worse for the best-off group. A metric based on
residents' real conditions scores it as clearly better. This is the core argument of the project:
**the choice of metric decides who counts**, and the complaint data alone hides the problems of
those who do not complain.

---

## 4. Comparison 3: real 2024-25 complaints

| Metric (real data, 8 windows) | A. FCFS | B. Efficiency-only | C. Fair, observed | **D. Ours** | D vs B (paired) |
|---|---|---|---|---|---|
| Reports waiting more than 72 h | **16.3%** | 18.4% | 17.8% | 17.8% | −0.6 pp [−1.1, −0.2]; better in 5, worse in 1, tied in 2 windows; Holm p = 0.34 |
| Worst-quartile SLA failures | **18.0%** | 19.8% | 19.1% | 18.7% | −1.1 pp [−1.7, −0.4]; Holm p = 0.63 |
| Mean wait | **33.5 h** | 35.8 h | 34.9 h | 34.8 h | −1.0 h [−1.9, −0.2]; better in 7/8 windows; Holm p = 0.16 |
| p90 wait | **66.1 h** | 77.5 h | 74.0 h | 73.6 h | −3.9 h |
| Best–worst quartile gap in SLA failures | 2.3 pp | 2.4 pp | 1.9 pp | 1.7 pp | −0.7 pp, not significant |

**Interpretation:**
- **Against the optimizer baseline B, D is never worse.** It is slightly better in most windows,
  but the differences of about 1 pp are not statistically significant after correcting for 11
  comparisons.
- **The gap between quartiles is already small on real data, about 2 pp.** There is little
  unfairness to remove.
- **The correction has nothing to fix here.** Low-income neighbourhoods file **3.3× more** heat
  complaints per renter household than high-income ones. Our estimator, trained on the previous
  season, finds their reporting probability slightly *higher* (0.85 in Q1 vs 0.76 in Q4). The
  correction therefore does not shift inspections towards them: Q1 gets 43.5% of inspections under
  both B and D.
- **FCFS has the shortest waits on real data.** Among the LPs, the fair ones are slightly faster
  than B, so the "price of fairness" against B is negative (−1.8% wait).
- **Capacity matters far more than policy.** Going from 25 to 45 inspectors reduces worst-quartile
  SLA failures from about 42% to about 6% for every policy.

**What this means:** on NYC heat complaints, the under-reporting bias the system is designed for
is **not present** in a form the data can detect. The real-data results show the system is **safe to
deploy**: it does no harm against the baseline and costs nothing in waiting time. They do not show
the fairness benefit. That benefit is demonstrated only where reporting really is biased, which
semi-synthetic data lets us control.

---

## 5. Why the system works: the mechanism in one picture

```mermaid
flowchart LR
    A[Unequal reporting<br/>Q1 reports 35% of problems,<br/>Q4 reports 80%] --> B[Complaint data shows<br/>Q1's need as much smaller<br/>than it is]
    B --> C1[Existing dispatch A/B/C:<br/>serves what is reported]
    C1 --> D1[Q1's hidden problems<br/>never inspected<br/>gap 34–35 pp]
    B --> E[Our estimator:<br/>repeat-report pattern<br/>→ reporting rate per NTA]
    E --> F[Corrected demand:<br/>hidden problems ≈ o·(1−p)/p]
    F --> G[Fair LP on corrected demand:<br/>quartile service ratios within 1+ε<br/>+ proactive inspections<br/>using idle capacity]
    G --> H[Gap 20.7 pp,<br/>+11,300 true problems inspected,<br/>Q1 waits 63.8 → 40.9 h]
```

The ingredients and what removing each does:

| Remove… | Result (semi-synthetic) | Shows that… |
|---|---|---|
| the correction, keeping fairness (C) | gap 33.7 pp (measured) | Fairness on observed data cannot see hidden problems |
| the correction *and* fairness (B) | gap 35.1 pp (measured) | The starting point |
| loosen the fairness constraint, keeping the correction (D with larger ε) | gap 19.6 → 24.5 pp as ε goes 0 → 0.5 (measured) | The fairness constraint is what turns corrected demand into reallocation. A correction-only efficiency LP (ε → ∞) was **not** run separately; it is a natural extra ablation |
| proactive inspections | By construction, hidden problems can then be served only if a resident eventually reports them | Looking for problems is the only lever for unreported ones |
| none: **D** (ε = 0.1) | **gap 20.7 pp** | |

---

## 6. Evidence quality

- **Paired design.** Every policy is replayed on identical complaints, so differences are not
  caused by different data.
- **Replication:** 8 real windows covering the whole season (quiet and overloaded periods),
  10 semi-synthetic seeds and 450 replays in total.
- **Statistics:**
  - 95% bootstrap CIs (10,000 resamples);
  - paired Wilcoxon signed-rank tests;
  - Holm correction for 11 comparisons.
- **Strength of the semi-synthetic results.** All headline differences have D better than B in
  10 of 10 seeds. This gives the smallest p-value the test can produce with 10 pairs (0.002, or
  0.023 after Holm).
- **Correctness of the machinery:**
  - 100/100 automated tests pass ([TEST_REPORT.md](TEST_REPORT.md));
  - the Kafka pipeline and the in-process simulator produce identical results;
  - the estimator recovers known truth;
  - the simulator reproduces HPD's real median wait within 10%.

## 7. Limits of the claim

1. The fairness gains are shown on **semi-synthetic** data. Their size depends on the assumed
   reporting gradient (0.35 → 0.80 by quartile), which is an assumption chosen to test the method.
2. The estimator is unbiased **when its count model is correctly specified**. In a "hurdle"
   scenario, where repeat calls carry no information about first-report probability, it removes only
   part of the bias (Q1 −58% instead of −65%) (`docs/estimator.md`).
3. On real data the negative-binomial estimator is not identified, so ZT-Poisson is used.
   Building size explains about 30% of the real-data reporting gradient (MapPLUTO check).
4. Proactive inspections use a 50% hit rate in the main study; at 10% D's worst-quartile gain
   shrinks from 7.7 to 3.7 pp (`results/RESULTS.md` §4b). Real canvassing costs are not modelled.
5. The simulation has no travel times, shifts or borough constraints, and B is a model of current
   practice, not HPD's actual decisions.

## 8. Bottom line

| Question | Answer |
|---|---|
| Does our system serve the worst-off income group better than existing approaches when reporting is biased? | **Yes.** −7.7 pp unresolved true problems vs the efficiency-only optimizer (10/10 seeds); the quartile gap is 41% smaller; 11,300 more true problems inspected per season |
| Is the correction the reason? | **Yes.** The same fairness LP without it changes the gap by only 1.4 pp |
| Is the fairness constraint needed, or is proactive search enough? | **Both are needed.** Correction without fairness (E) gets half of D's worst-quartile gain and a quarter of its gap reduction |
| Does it survive other assumptions? | **Mostly.** D helps under every reporting gradient, reversed included, and at a 10% hit rate. It stops helping when repeat reports carry no information (hurdle) |
| Over several seasons? | In a simulated feedback loop, efficiency-only dispatch widens the gap from 35 to 45 pp; D narrows it from 21 to 10 pp, partly by making Q4's service worse |
| Does it cost anything? | **Yes, and the cost is measurable and tunable:** wasted proactive visits and slower service for the best-reporting quartile, controlled by ε |
| Does it help on real NYC heat complaints? | **Not measurably.** Within about 1 pp of the baseline, never worse. Low-income areas already report more, and capacity dominates |
| Does it beat HPD? | **Not claimed and not testable.** HPD's decisions are not public |
