# Guide to writing the research paper

This guide collects everything needed to write a research paper on this project:
- the research framing;
- related work, with references;
- the mathematics;
- the system;
- data and experimental setup;
- results and how to present them;
- verification and validation;
- real-world use;
- future work;
- a section-by-section outline.

Every number comes from this repository, and the source file is named next to it. Re-run
`uv run python -m evaluate.run_experiments` before submission and update the numbers if anything changes.

Related documents:
- [Overview.md](Overview.md)
- [Architecture.md](Architecture.md)
- [Results.md](Results.md)
- [results/RESULTS.md](../results/RESULTS.md)
- [formulation.md](formulation.md)
- [estimator.md](estimator.md)
- [TEST_REPORT.md](TEST_REPORT.md)

---

## 0. The paper in one paragraph (draft abstract)

> City agencies increasingly dispatch field resources from resident complaints, but complaints
> measure the propensity to report as much as the need. We study the dispatch of housing
> inspectors in response to New York City 311 heat and hot-water complaints. We propose a
> bias-aware fair dispatch method with four parts:
> (i) estimate each neighbourhood's reporting probability from the distribution of repeat reports
> per incident, using zero-truncated count models;
> (ii) correct the observed backlog for unreported problems;
> (iii) allocate inspections every cycle with a linear program that bounds the ratio of expected
> waits between income quartiles, derived from Little's law;
> (iv) allow proactive inspections where hidden demand is estimated.
> We implement the method as a closed-loop, deterministic streaming system (Kafka Streams +
> Python LP service) and evaluate 12 policies on 8 real four-week windows of 2024–25 complaints
> (280k reports) and on 10 semi-synthetic seasons with known ground truth.
> When reporting is biased against low-income areas, the method reduces the share of the worst-off
> quartile's true problems that go uninspected from 75.4% to 67.7% compared with an
> efficiency-only optimizer. It narrows the income-quartile gap by 41% (35.1 → 20.7 pp), and
> inspects 14% more true problems in total by using idle capacity. A fairness constraint on
> observed complaints alone barely changes the gap (33.7 pp).
> On real complaints, where low-income neighbourhoods report 3.3× more per renter household,
> all optimised policies perform within about 1 pp of each other.
> Our results show that fairness in complaint-driven services must be defined on corrected
> demand, and that the direction of reporting bias must be measured rather than assumed.

Adjust the length to the venue (150–250 words). Keep the last two sentences: they are the
honest, publishable insight.

---

## 1. Research framing

### 1.1 Research questions

| RQ | Question | Where answered |
|---|---|---|
| RQ1 | Can the reporting probability of each neighbourhood be recovered from complaint data alone, and how much does ignoring it bias the measured need per income group? | Estimator validation (§7.1) |
| RQ2 | Does a fairness-constrained dispatcher on **corrected** demand reduce income disparities in *true* problems left uninspected, compared with efficiency-only and fairness-on-observed-data dispatch? | Main study, semi-synthetic (§8.2) |
| RQ3 | What does fairness cost (waiting time, wasted inspections, service to other groups), and how does ε trade these off? | Price of fairness, ablation (§8.2–8.3) |
| RQ4 | What happens on real NYC heat complaints? | Main study, real (§8.4) |
| RQ5 | How robust are the conclusions to capacity and decision-cycle length? | Sensitivity (§8.5) |

### 1.2 Hypotheses (state them before the results)

- **H1.** Raw complaint counts under-state need most in the lowest-reporting quartile. A
  repeat-report estimator removes this bias when its count model is correctly specified.
- **H2.** Fairness constraints on observed complaints cannot reduce disparities in *unreported*
  problems. Fairness on corrected demand can.
- **H3.** The fairness benefit has a price that is controllable through ε.
- **H4.** If the observed reporting gradient on real data is weak or reversed, the policies will
  differ little on real data.

All four are supported. H4 is supported in a direction worth stating explicitly: the real data
show *higher* reporting in low-income areas.

### 1.3 Contributions (suggested wording)

1. **Method.** A dispatch formulation that combines under-reporting correction with online
   group-fair allocation. It has three parts:
   - hidden demand h_i = o_i(1 − p_i)/p_i enters both the fairness denominators and the feasible
     set, through proactive inspections;
   - the fairness constraint is linear and derived from Little's law;
   - a single parameter ε sets the trade-off.
2. **System.** An open, reproducible closed-loop streaming testbed. Real 311 complaints are
   replayed in event time through Kafka Streams. A Python LP service makes each decision, and
   lockstep makes runs deterministic. A verified in-process mirror allows large studies.
3. **Evidence.** A replicated, paired evaluation:
   - 12 policies; 8 real windows and 10 semi-synthetic seeds, 450 replays in total;
   - bootstrap CIs and Holm-corrected Wilcoxon tests;
   - an ablation separating the effect of the correction from the effect of the fairness constraint;
   - a sensitivity analysis.
4. **Empirical insight.** On NYC heat complaints, the complaint data shows low-income
   neighbourhoods reporting *more* per renter household. Under this data, bias-aware fairness neither
   helps nor hurts. Its benefit depends on reporting bias that must first be measured.

### 1.4 What is novel (and what is not)

| Element | Prior work | This project's novelty |
|---|---|---|
| Under-reporting in 311 data | Documented and estimated (Kontokosta et al. 2017; Kontokosta & Hong 2021; Liu et al. 2024; Agostini et al. 2024; **Boxer et al. 2025 on NYC heat/hot water specifically**) | We do not claim the estimation idea. Our estimator is a simple zero-truncated repeat-report model in the spirit of capture–recapture and Liu et al. The novelty is **using the estimate inside an online dispatch optimisation** and measuring the downstream effect on true outcomes |
| Fair allocation | Price of fairness (Bertsimas et al. 2011), fair dynamic rationing (Manshadi et al. 2023), equity in public services (Marsh & Schilling 1994; Mandell 1991) | Fairness defined on **corrected** demand. A Little's-law wait-ratio constraint across income groups. **Proactive** decisions that reach unobserved demand |
| Biased data → biased decisions | Feedback loops (Ensign et al. 2018), residual unfairness (Kallus & Zhou 2018) | A concrete operational setting with ground-truth-controlled experiments showing that fairness on observed data leaves the disparity in place |
| Streaming systems | Kafka Streams (Wang et al. 2021) | Deterministic event-time closed loop for policy evaluation (lockstep, TICKs), verified equal to an in-process mirror |

**Be careful:** Boxer et al. (2025) estimate under-reporting for the *same* complaint type in the
same city. Read it before writing, and make the related work and discussion consistent with its
findings. In particular, compare their estimated direction of bias by neighbourhood type with our
real-data finding (higher reporting per renter household in low-income NTAs). The two may differ
because of the unit (building vs NTA), the normalisation (per renter household vs per problem) or
the method. Discuss this explicitly rather than ignoring it.

---

## 2. Problem statement (formal)

- NYC is partitioned into neighbourhoods i ∈ N (NTAs). Each residential NTA has an income quartile
  q(i) ∈ {1, 2, 3, 4}, where 1 is lowest.
- Heating problems (incidents) arise in buildings over time. Each incident is reported zero or
  more times.
- Time is divided into dispatch cycles of length Δ = 4 h.
- At each cycle boundary t the dispatcher observes, for each NTA:
  - the open reported incidents o_i(t);
  - their ages;
  - the income quartile.
- It has M = K · C inspections available: K inspectors × C inspections per cycle.
- It chooses reactive inspections (closing reported incidents, oldest first) and proactive
  inspections (searching for unreported incidents).

**Goal:** keep waiting times short while keeping service equitable across income quartiles,
where *service* refers to all problems, not only reported ones. The difficulty is that
unreported problems are invisible, and their share differs by neighbourhood.

---

## 3. Related work

**Bibliographic details marked ✔ were checked online on 2026-12-08.** Check the others against
Google Scholar or the DOI before citing.

### 3.1 Bias in resident-reported (311) data
- ✔ Kontokosta, C. E., & Hong, B. (2021). Bias in smart city governance: How socio-spatial
  disparities in 311 complaint behavior impact the fairness of data-driven decisions.
  *Sustainable Cities and Society*, 64, 102503. doi:10.1016/j.scs.2020.102503.
- Kontokosta, C., Hong, B., & Korsberg, K. (2017). Equity in 311 reporting: Understanding
  socio-spatial differentials in the propensity to complain. *Bloomberg Data for Good Exchange*.
  arXiv:1710.02452.
- Minkoff, S. L. (2016). NYC 311: A tract-level analysis of citizen–government contacting in New
  York City. *Urban Affairs Review*, 52(2), 211–246.
- O'Brien, D. T., Sampson, R. J., & Winship, C. (2015). Ecometrics in the age of big data:
  Measuring and assessing "broken windows" using large-scale administrative records.
  *Sociological Methodology*, 45(1), 101–147.

**What to say:** 311 reporting propensity varies with socio-economic and demographic factors, so
counts conflate need with propensity. Data-driven service allocation inherits this.

### 3.2 Estimating under-reporting
- ✔ **Boxer, K. S., Hong, B., Kontokosta, C. E., & Neill, D. B. (2025).** Estimating reporting
  bias in 311 complaint data. *Annals of Applied Statistics*, 19(2), 1691–. doi:10.1214/24-AOAS2003.
  Same complaint type (NYC heat/hot water). This is the closest prior work: read it in full.
- ✔ Liu, Z., Bhandaram, U., & Garg, N. (2024). Quantifying spatial under-reporting disparities in
  resident crowdsourcing. *Nature Computational Science*, 4, 57–65. doi:10.1038/s43588-023-00572-6.
  They use duplicate reports to estimate reporting rates without ground truth. Our estimator
  follows the same idea.
- ✔ Agostini, G., Pierson, E., & Garg, N. (2024). A Bayesian spatial model to correct
  under-reporting in urban crowdsourcing. *Proceedings of AAAI-24*, 38(20), 21888–21896.
  Applied to NYC flooding reports; it also discusses inspection allocation.
- Population-size estimation from zero-truncated counts (the statistical basis of our estimator):
  - Zelterman, D. (1988). Robust estimation in truncated discrete distributions with application
    to capture–recapture experiments. *Journal of Statistical Planning and Inference*, 18, 225–237.
  - Chao, A. (1987). Estimating the population size for capture–recapture data with unequal
    catchability. *Biometrics*, 43, 783–791.
  - Böhning, D., & van der Heijden, P. G. M. (2009). A covariate adjustment for zero-truncated
    approaches to estimating the size of hidden and elusive populations. *Annals of Applied
    Statistics*, 3(2), 595–610.

**What to say:** our estimator is deliberately simple and transparent. The contribution is to
couple estimation with dispatch and to evaluate the coupling against ground truth.

### 3.3 Fair and equitable resource allocation
- Bertsimas, D., Farias, V. F., & Trichakis, N. (2011). The price of fairness. *Operations
  Research*, 59(1), 17–31.
- Bertsimas, D., Farias, V. F., & Trichakis, N. (2012). On the efficiency–fairness trade-off.
  *Management Science*, 58(12), 2234–2250.
- ✔ Manshadi, V., Niazadeh, R., & Rodilitz, S. (2023). Fair dynamic rationing. *Management Science*,
  69(11), 6818–6836. doi:10.1287/mnsc.2023.4700. Online max-min fill rates under unknown demand.
- Lien, R. W., Iravani, S. M. R., & Smilowitz, K. R. (2014). Sequential resource allocation for
  nonprofit operations. *Operations Research*, 62(2), 301–317.
- Marsh, M. T., & Schilling, D. A. (1994). Equity measurement in facility location analysis: A
  review and framework. *European Journal of Operational Research*, 74(1), 1–17.
- Mandell, M. B. (1991). Modelling effectiveness–equity trade-offs in public service delivery
  systems. *Management Science*, 37(4), 467–482.

**What to say:** fairness formulations assume the demand of each group is observed or forecast
without bias. We relax that assumption.

### 3.4 Fairness when data are produced by biased processes
- ✔ Ensign, D., Friedler, S. A., Neville, S., Scheidegger, C., & Venkatasubramanian, S. (2018).
  Runaway feedback loops in predictive policing. *Proceedings of FAT\* 2018*, PMLR 81, 160–171.
- ✔ Kallus, N., & Zhou, A. (2018). Residual unfairness in fair machine learning from prejudiced
  data. *Proceedings of ICML 2018*, PMLR 80, 2439–2448.
- Lum, K., & Isaac, W. (2016). To predict and serve? *Significance*, 13(5), 14–19.

**What to say:** fairness adjustments applied to biased observations can preserve the bias. Our
ablation (C vs D) is a concrete operational instance of this.

### 3.5 Systems
- ✔ Wang, G., et al. (2021). Consistency and completeness: Rethinking distributed stream
  processing in Apache Kafka. *Proceedings of SIGMOD 2021*, 2602–2613.
- Kreps, J., Narkhede, N., & Rao, J. (2011). Kafka: A distributed messaging system for log
  processing. *NetDB Workshop*.
- Huangfu, Q., & Hall, J. A. J. (2018). Parallelizing the dual revised simplex method.
  *Mathematical Programming Computation*, 10, 119–142 (HiGHS).

### 3.6 Statistics used
- Efron, B., & Tibshirani, R. J. (1993). *An Introduction to the Bootstrap*. Chapman & Hall.
- Wilcoxon, F. (1945). Individual comparisons by ranking methods. *Biometrics Bulletin*, 1(6), 80–83.
- Holm, S. (1979). A simple sequentially rejective multiple test procedure. *Scandinavian Journal
  of Statistics*, 6(2), 65–70.
- Little, J. D. C. (1961). A proof for the queuing formula L = λW. *Operations Research*, 9(3), 383–387.

### 3.7 Gap statement (use in the introduction)
> Prior work either estimates reporting bias in 311 data or allocates resources fairly given
> observed demand. To our knowledge, no work integrates reporting-bias correction into an
> online, fairness-constrained dispatch policy and evaluates the effect on true (including
> unreported) problems with ground-truth-controlled experiments.

Verify the "to our knowledge" claim with a final search (Scholar: "under-reporting" + "fair
allocation" + "311"/"crowdsourcing" + "dispatch"/"inspection"). Agostini et al. (2024) discuss
inspection allocation, so describe precisely how our *online, constrained, closed-loop* setting
differs.

---

## 4. Method: mathematics and technical details

### 4.1 Notation

| Symbol | Meaning |
|---|---|
| i ∈ N, q(i) | NTA and its income quartile (1 = lowest) |
| Δ | cycle length (4 h); t = cycle index |
| o_i(t) | open reported incidents in NTA i at cycle t |
| a_i(t) | mean age of NTA i's open incidents (days) |
| p_i | probability that an incident in NTA i is reported at least once |
| h_i(t) | estimated hidden (unreported) open incidents |
| x_i, y_i | reactive and proactive inspections (decision variables) |
| K, C, M = KC | inspectors, inspections per inspector per cycle, capacity |
| η | probability that a proactive inspection finds a hidden incident (0.5) |
| γ | urgency exponent (1) |
| ε | fairness slack (0, 0.1, 0.25, 0.5) |

### 4.2 Incidents
Reports are grouped by building key (BBL, else normalised address). Consecutive reports from one
building at most g = 3 days apart form one incident. Over 2023–25, 514,871 reports form 216,421
incidents, or 2.38 reports per incident.

### 4.3 Reporting-probability estimation
Let N ≥ 0 be the number of reports an incident in NTA i receives. Only N ≥ 1 is observed.

- **ZT-Poisson.** N ~ Poisson(μ_i), so P(N = n | N ≥ 1) = e^{−μ_i} μ_i^n / (n! (1 − e^{−μ_i})).
  - The MLE solves μ_i / (1 − e^{−μ_i}) = n̄_i, the observed mean.
  - p_i = 1 − e^{−μ_i}.
- **ZT-NegBin** (shared dispersion k).
  - P(N = n | N ≥ 1) = NB(n; μ_i, k) / (1 − (k/(k+μ_i))^k).
  - p_i = 1 − (k/(k+μ_i))^k.
  - k is chosen by profile likelihood: a bounded search over log k ∈ [log 0.05, log 50], with a
    vectorised golden-section search for each μ_i inside it.
- **Partial pooling.** Each NTA's histogram of N is augmented with 30 pseudo-incidents
  distributed like its quartile's histogram (empirical Bayes). Counts above 30 are censored.
- **Estimated true incidents:** Î_i = (observed incidents_i) / p̂_i.
- **Identification** rests on the assumption that an NTA's propensity to file the first report
  and its propensity to file repeat reports move together. State this assumption prominently.
  The *hurdle* scenario (§7.1) shows what happens when it fails.
- **No leakage.** p̂ is estimated on the previous season (2023-24) and applied to 2024-25.

### 4.4 Demand correction
h_i(t) = o_i(t) · (1 − p̂_i) / p̂_i.

The hidden stock is assumed proportional to the reported stock, in the ratio of unreported to
reported incidents. Raw (uncorrected) demand sets h_i = 0.

### 4.5 Dispatch LP (solved every cycle)

$$\max_{x,y}\ \sum_{i} w_i\,(x_i + \eta\,y_i), \qquad w_i = (1 + a_i)^{\gamma}$$

subject to

$$\sum_i (x_i + y_i) \le M, \qquad 0 \le x_i \le o_i, \qquad 0 \le y_i \le h_i,$$

$$(1+\varepsilon)\, D_r\, S_q \;\ge\; D_q\, S_r \qquad \forall q \ne r \text{ with } D_q, D_r > 0,$$

where

$$S_q = \sum_{i:q(i)=q} (x_i + \eta y_i) \quad\text{(problems served)}, \qquad D_q = \sum_{i:q(i)=q} (o_i + h_i) \quad\text{(problems present)}.$$

**Derivation of the fairness constraint (put this in the paper).**
1. Treat quartile q's open problems as a queue with D_q items, served at rate S_q per cycle.
2. By Little's law, L = λW. In a stationary regime, the expected time a problem spends in
   quartile q's queue is W_q ∝ D_q / S_q.
3. Bounding the worst-to-best ratio of expected waits, max_q W_q / min_r W_r ≤ 1 + ε, means
   D_q / S_q ≤ (1+ε) D_r / S_r for all pairs.
4. Multiplying out gives a constraint that is **linear** in (x, y).
5. With ε = 0 it equalises the service ratio S_q / D_q across quartiles.

**Properties** (state as propositions with short proofs):
- *P1 (feasibility).* x = y = 0 satisfies every constraint, so the LP is always feasible.
- *P2 (nesting).* As ε → ∞ the fairness constraints become slack, and the LP reduces to the
  efficiency LP on the same demand.
- *P3 (blindness of observed-demand fairness).* Under raw demand, h_i = 0 forces y = 0, and
  D_q counts only reported problems. No allocation can then target unreported incidents, and the
  constraint equalises service relative to *reported* need only. This formalises why C cannot
  close the true-problem gap.
- *P4 (proactive only after reactive).* Since η < 1 and weights are equal within an NTA, an
  optimal solution never uses y_i > 0 while x_i < o_i in the same NTA, unless the fairness
  constraint forces it. Check this claim against the LP before stating it as a theorem; the toy
  test `test_dispatch_lp.py` covers the basic case.
- *Rounding.* The LP is solved with HiGHS and rounded by largest remainder within bounds and
  capacity (x first, then y). This violates the fairness ratio by at most one inspection per NTA per
  cycle.

**Variants.**
- **Max-min (lexicographic):**
  1. maximise t subject to S_q ≥ t D_q for all q;
  2. fix t ≥ t* − 10⁻⁷, then maximise the efficiency objective.
- **FCFS:** serve the M oldest open incidents city-wide, with no optimisation.

### 4.6 Proactive-inspection outcome model (evaluation)
Each proactive inspection in NTA i finds one active, unreported incident of NTA i with
probability η = 0.5, if one exists. Hits are sampled with a fixed seed. A true incident counts as
resolved if it is inspected (reactively or proactively) before it ends naturally. Incident
durations follow the generator in §6.2.

### 4.7 Metrics (definitions to include)
Only reports or incidents created inside the measured window count. Waits are censored at the end
of the replay.

| Metric | Definition |
|---|---|
| Wait of report r | resolution time − report time (hours) |
| SLA failure share | share of reports with wait > 72 h or never resolved |
| True-unresolved share (semi-synthetic) | share of true incidents never inspected before they end |
| Worst quartile | max over q of the quartile metric |
| Gap | max_q − min_q |
| Ratio | max_q / min_q |
| Gini of NTA mean waits | G = Σ_{k=1}^{n} (2k − n − 1) x_(k) / (n Σ_k x_k), with x sorted ascending |
| Utilisation | (reactive + proactive inspections) / (M × cycles) |
| Wasted proactive share | proactive inspections that find nothing / proactive inspections |
| Price of fairness (per unit) | PoF = W̄_policy / W̄_B − 1 (relative change of mean wait vs baseline B) |

### 4.8 Statistics
- **Units.** Real data uses 8 fixed, consecutive, non-overlapping 4-week windows of 2024-25, each
  with a 7-day warm-up and a 7-day drain. Semi-synthetic data uses 10 independent seeds.
- **CIs.** 95% percentile bootstrap over units, B = 10,000 resamples, seed 11.
- **Paired tests.** Policy vs B on the same units: two-sided Wilcoxon signed-rank, then Holm
  correction across the 12 non-baseline policies for each metric. Note the minimum attainable p:
  2/2^n = 0.0078 for n = 8 and 0.0020 for n = 10. After Holm with m = 12 these become 0.094 and
  0.023. **State this in the paper**, because it explains why consistent real-data effects are
  "not significant".

---

## 5. System description (for the "System" or "Implementation" section)

Draw on [Architecture.md](Architecture.md). The key points:

- **Closed loop.** The replayer (Java) sends complaints in event-time order, with a TICK at every
  4-hour boundary. Kafka Streams keeps the backlog per NTA in a RocksDB state store, joins the
  NTA equity table (GlobalKTable), and emits a city-wide snapshot as a dispatch request. The
  Python service corrects the demand, solves the LP and returns an assignment. The stream closes
  the oldest incidents and logs resolutions.
- **Determinism (lockstep).** The replayer waits for each cycle's assignment before sending later
  events. Snapshot t therefore contains exactly the reports before t and the assignments of
  earlier cycles. Runs are reproducible bit for bit, which is essential for paired experiments on a
  streaming system.
- **Event-time semantics.** Punctuation is on stream time and aligned to the cycle. Late reports
  keep their own timestamps, and emitted snapshots are never revised. These rules are tested with
  TopologyTestDriver.
- **Two backends.** Kafka (end to end) and an in-process mirror (used for the 450-run study).
  Equivalence is proven by shared-scenario tests on both sides and by an integration test comparing
  resolutions exactly.
- **Contracts.** The JSON Schemas for all five topics are validated in both languages.
- **Performance figures to report:**
  - full study: 450 replays in about 43 minutes on 3 worker processes;
  - each LP solves in milliseconds; there is one LP per cycle and about 1,460 cycles per
    semi-synthetic season.
  - Measure per-cycle LP time if a reviewer may ask: wrap `dispatch()` with a timer on one season.
- **Engineering lessons worth one paragraph:**
  - Kafka topics holding *historical* event timestamps need `retention.ms = −1`. Otherwise the
    broker deletes data mid-run.
  - Resetting a Kafka Streams application requires deleting its changelog topics. Wiping the local
    state alone lets the old state be restored.
  - The integration test caught both problems.

---

## 6. Data and experimental setup

### 6.1 Data
- **Complaints.** 311 `HEAT/HOT WATER` complaints, agency HPD, NYC Open Data (`erm2-nwe9`).
  Heating seasons 2023-24 (used to estimate p) and 2024-25 (replayed: 280,396 reports with NTA).
- **Neighbourhoods and income.** 2020 NTAs (262; 197 residential with a quartile). ACS 2020–2024
  5-year B19013 (median household income) and B25003 (tenure). Income quartiles are over
  residential NTAs, using the household-weighted mean of tract medians.
- **Motivation statistics** (`notebooks/01_motivation.ipynb`): low-income NTAs file 3.3× more
  complaints per renter household than high-income ones, and their complaints close faster.

### 6.2 Semi-synthetic generator
- Real NTAs, renter households and onset timing.
- True incident rate per NTA: rate_i = observed incidents_i / renter households_i / p_{q(i)}, so
  low-income areas keep their higher true rates.
- Reporting probability per NTA: p_q = (0.35, 0.50, 0.65, 0.80) for Q1–Q4, with logit noise of
  sd 0.3 at NTA level, drawn once.
- Reports per incident follow NB(μ, k = 1.5), with μ chosen so that 1 − (k/(k+μ))^k = p_i.
- Alternative processes, used only for estimator validation:
  - Poisson: μ = −ln(1 − p);
  - hurdle: reported with probability p, then 1 + Poisson(1.2) reports.
- Incident duration has mean 7 days; the first-report delay has mean 6 h.
- p is estimated on an independent synthetic estimation season.

### 6.3 Experimental design
- **Policies (12).**
  - A: FCFS.
  - B: efficiency LP, the **baseline**.
  - C: fair LP on observed demand, ε ∈ {0, 0.1, 0.25, 0.5}.
  - D: fair LP on corrected demand, same ε values.
  - Max-min LP on observed and on corrected demand.
- **Capacity.** K = 35 inspectors, C = 4 inspections per cycle, Δ = 4 h. Calibrated so that FCFS
  reproduces HPD's observed median wait.
- **SLA:** 72 h. **η = 0.5.** **γ = 1.**
- **Sensitivity** for B, C and D at ε = 0.1, with 5 semi-synthetic seeds and the 8 real windows:
  - K ∈ {25, 30, 35, 40, 45};
  - Δ ∈ {2, 4, 8} h.
- **Reproducibility.** All parameters are in `config.yaml` and all seeds are fixed. Running
  `uv run python -m evaluate.run_experiments` regenerates every table and figure, and
  `--plot-only` redraws them from the saved CSVs.

---

## 7. Verification and validation (a dedicated section; reviewers value it)

### 7.1 Validation of the estimator (H1)
Bias of the estimated quartile totals, over 20 replicates; all SDs ≤ 1.2 pp
(`results/estimator_validation.csv`, `docs/estimator.md`):

| Process | Method | Q1 | Q2 | Q3 | Q4 |
|---|---|---|---|---|---|
| NegBin | raw counts | −65% | −52% | −37% | −21% |
| | quartile-normalised | −76% | −50% | −35% | +53% |
| | ZT-Poisson | −34% | −31% | −26% | −18% |
| | **ZT-NegBin** | **0%** | **0%** | **0%** | **0%** |
| Poisson | ZT-Poisson | 0% | 0% | 0% | 0% |
| Hurdle (misspecified) | ZT-NegBin | −58% | −43% | −24% | −5% |

On real data ZT-NegBin is not identified: k goes to its lower bound because repeat counts are
heavy-tailed, as large buildings generate many calls. Real-data dispatch therefore uses
ZT-Poisson, which implies p of 0.85 for Q1 down to 0.76 for Q4. Report this honestly. It is also
a finding.

### 7.2 Validation of the simulator
- With K = 35, FCFS gives a median wait of 37.8 h, against HPD's observed 42.0 h (−10%).
- The Spearman correlation of NTA median waits is 0.38.
- The simulator has no quartile differences in median wait (about 38 h everywhere), while HPD's
  medians range from 39 to 47 h.

Use these numbers to argue *plausibility*, not *fidelity*.

### 7.3 Verification (the system does what it specifies)
100 automated tests, all passing ([TEST_REPORT.md](TEST_REPORT.md)):
- Hand-solved LP optima.
- Property-based tests (hypothesis):
  - capacity respected;
  - bounds and non-negativity;
  - conservation: reported = open + resolved.
- Kafka Streams topology tests:
  - punctuation on event time;
  - a snapshot in every cycle, including empty ones;
  - the GlobalKTable join;
  - sliding arrival windows;
  - late reports and assignments;
  - duplicate ticks;
  - determinism.
- JSON-Schema contract tests in both languages.
- Python/Java parity on a shared scenario.
- API tests.
- One end-to-end Kafka integration test with exact equality to the in-process simulator.

Line coverage is 58% for Python and 47% for Java.

---

## 8. Results to report (and how)

Use the tables in [Results.md](Results.md) and [results/RESULTS.md](../results/RESULTS.md).
Suggested paper elements:

### 8.1 Table 1: main comparison
Show both test beds side by side, for policies A, B, C (ε = 0.1) and D (ε = 0 and 0.1), with
mean [95% CI] and Holm p vs B.
- Semi-synthetic columns: worst-quartile true unresolved, gap, total true problems inspected,
  worst-quartile SLA failures, mean wait, utilisation.
- Real columns: SLA failures, worst-quartile SLA failures, mean wait, gap.

### 8.2 Key semi-synthetic numbers (RQ2, RQ3)

| | B | D (ε = 0.1) | Δ | Evidence |
|---|---|---|---|---|
| Worst-quartile true unresolved | 75.4% | 67.7% | −7.7 pp [−7.8, −7.6] | 10/10 seeds, Holm p = 0.023 |
| Quartile gap (true) | 35.1 pp | 20.7 pp | −41% | 10/10 |
| True problems inspected per season | 81,700 | 92,900 | +14% | 10/10 |
| Q1 mean wait (reported) | 63.8 h | 40.9 h | −22.9 h | |
| Q4 mean wait (reported) | 49.7 h | 72.2 h | +22.5 h | the price |
| Worst-quartile SLA failures (reported) | 36.7% | 40.5% | +3.8 pp | the price |
| Wasted proactive inspections | – | 52% | | follows from η = 0.5 |
| Utilisation | 72% | 81% | | proactive work uses idle capacity |

C (fair, observed) has a gap of 33.7 pp. This is the key ablation for H2.

### 8.3 Figures (all in `figures/`, 300 dpi)

| Fig. | File | Suggested caption |
|---|---|---|
| 1 | (draw) system diagram from Architecture.md §2.3 | Closed-loop streaming testbed |
| 2 | `nta_income_quartiles.png` + `motivation_reporting_intensity.png` | Income quartiles and complaints per renter household |
| 3 | `estimator_validation.png` | Estimator bias per quartile under three reporting processes |
| 4 | `price_of_fairness.png` | Price of fairness: quartile gap vs mean-wait change relative to B, with 95% CIs. D traces a frontier on semi-synthetic data; on real data all LPs overlap |
| 5 | `quartile_failures.png` | Failures by income quartile (A–D) with CIs |
| 6 | `value_of_correction.png` | Ablation: correction on (D) vs off (C) across ε |
| 7 | `nta_map_before_after.png` | Per-NTA change D − B |
| 8 | `sensitivity.png` | Sensitivity to inspectors and cycle length |
| 9 | `failure_timeseries.png` | Overdue reports per quartile over the demo week |

Pick 5–6 for a conference paper; Figures 4, 5 and 6 are essential.

### 8.4 Real-data results (RQ4): write them as a finding, not a failure
- D vs B: SLA failures fall from 18.4% to 17.8% (−0.6 pp [−1.1, −0.2]), and mean wait falls by
  1.0 h (better in 7 of 8 windows). Neither is significant after Holm, because the minimum attainable
  adjusted p is 0.086.
- The gap is already about 2 pp. Inspection shares per quartile are unchanged (Q1 43.5%).
- FCFS has the shortest real waits (33.5 h vs 35.8 h for B).
- **Explanation:** the real data show no under-reporting gradient against low-income areas. Our
  estimator even finds slightly higher reporting there. Reconcile this with Boxer et al. (2025).

### 8.5 Sensitivity (RQ5)
- **Real data.** Capacity dominates: worst-quartile SLA failures are about 42% at K = 25 and
  about 6% at K = 45 for every policy, and policies stay within 1 pp of each other.
- **Semi-synthetic data.** D's advantage in the worst quartile grows with capacity: −3.9 pp at
  K = 25, −7.7 at 35 and −9.8 at 45. Cycle length changes results by less than 1 pp.

### 8.6 Ablation, robustness and feedback (`results/RESULTS.md` §4b)
- **Ablation (E).** Correction without fairness gets about half of D's worst-quartile gain
  (−4.1 vs −7.7 pp) and a quarter of its gap reduction (−3.9 vs −14.3 pp), at no reported-service
  cost. Write it as: the correction finds hidden problems; fairness decides where to look.
- **Robustness.** D helps under none, mild, strong and *reversed* gradients (−1.9 to −8.7 pp, all
  10/10 seeds) and at hit rates 0.1–0.75 (−3.7 to −9.6 pp). Under the hurdle scenario it equals C.
  Present the hurdle result as the method's boundary, not as a footnote.
- **Feedback loop.** Over five seasons, B widens the gap (35 → 45 pp) and lets Q1's reporting decay
  (0.35 → 0.26); D narrows it (21 → 10 pp) and holds Q1's reporting, while Q4's reporting falls
  (0.79 → 0.57). State the levelling-down part explicitly.

---

## 9. Discussion points

1. **Fairness metrics on complaint data are not neutral.** On reported complaints D looks *less*
   fair (higher Gini of waits, worse Q4). On true problems it is much fairer. The metric decides
   who counts.
2. **Fairness on observed data preserves the hidden disparity** (C vs D). This connects to
   residual unfairness (Kallus & Zhou 2018) and to feedback loops (Ensign et al. 2018).
3. **Fairness can be efficient when there is idle capacity.** In this setting proactive search
   turns slack into resolved problems, which is the source of the +14%.
4. **Measure before you correct.** The direction of reporting bias is an empirical question. NYC
   heat complaints contradict the default assumption that poorer areas under-report.
5. **Capacity versus policy.** On real data, ten more inspectors matter more than any policy.
   This is important for practitioners.

## 10. Real-world use

- **Shadow mode first.** Run the dispatcher alongside current operations, using the same live 311
  feed through Kafka, and log what it *would* do. The decision log already explains every cycle
  relative to an efficiency-only baseline.
- **Proactive inspections as targeted sweeps.** HPD and similar agencies already run proactive
  programmes. The LP indicates where hidden demand is likely and how much capacity to give it.
- **Policy knob.** ε gives decision-makers an explicit equity–efficiency setting, with the
  price shown (Figure 4).
- **Transferability.** The pipeline is generic: complaint stream → per-area backlog → LP. It
  applies to other complaint types (pests, mould, noise, street conditions) and other cities with
  311 data, and it is most useful where under-reporting is documented.
- **Governance and ethics.**
  - Reporting-rate estimates must not become a basis for deprioritising high-reporting
    neighbourhoods without review.
  - Proactive inspections have tenant-privacy and landlord-relations implications.
  - Publish ε and the metrics used.

## 11. Limitations and threats to validity (write them out)

- **Construct.** "True problems" exist only in semi-synthetic data. The reporting gradient
  (0.35 → 0.80) is an assumption.
- **Estimator.** Identification relies on the repeat-report assumption. It fails in the hurdle
  scenario, and ZT-NegBin is not identified on real data. Building size explains about 30% of the
  real-data reporting gradient (MapPLUTO stratification, `docs/estimator.md`); the rest remains.
- **Simulator.** There are no travel times, shifts or borough assignments, and an inspection
  closes a whole building incident. It reproduces HPD's median wait within 10% but captures NTA
  variation only weakly (ρ = 0.38).
- **Baseline.** B models current practice. HPD's real decision rules are unknown.
- **Proactive model.** A hit rate of 0.5 in the main study, with no extra cost per proactive visit.
  The robustness study varies it from 0.1 to 0.75 (`results/robustness_table.csv`).
- **Statistics.** n = 8 real windows limits power, and the sensitivity study uses 5 seeds.
- **Feedback loop.** Its form (logistic response to SLA failures, β = 2) is assumed, not estimated.
- **External validity.** One city, one complaint type, two seasons.

## 12. Future improvements

1. **Better estimator:**
   - building-level counts with log(residential units) from PLUTO as an offset (this could also
     fix the NegBin degeneracy; the stratified check in `estimate.building_size` is done);
   - spatial pooling (cf. Agostini et al. 2024);
   - comparison with the Boxer et al. (2025) estimates.
2. **Learning p online.** Update reporting probabilities from proactive-inspection outcomes
   (hits and misses), as an explore–exploit problem.
3. **Richer operations:** routing and travel times, inspector shifts, borough teams, re-inspections.
4. **Other fairness notions:** NTA-level rather than quartile-level fairness, max-min over NTAs,
   and fairness over time (cumulative).
5. **Other domains:** complaint types with documented under-reporting, and other cities.
6. ~~Extra ablation (efficiency LP on corrected demand)~~: done, policy E.
7. **Field validation:** compare predicted hidden demand with HPD proactive-inspection or
   violation records (e.g. HPD Housing Maintenance Code Violations on NYC Open Data).

---

## 13. Paper outline (8–10 pages, two-column; adapt to the venue)

| Section | Content | Length |
|---|---|---|
| 1 Introduction | Problem, motivating statistic (3.3×), gap, contributions, headline result plus the honest real-data finding | 1 page |
| 2 Related work | §3 of this guide, condensed into 4 paragraphs | 0.75 page |
| 3 Problem and model | §2 and §4.1–4.4 | 1 page |
| 4 Fair dispatch LP | §4.5 with derivation, propositions, variants | 1 page |
| 5 System | §5, Figure 1 | 0.75 page |
| 6 Data and setup | §6 | 0.75 page |
| 7 Validation | §7.1–7.2 (estimator, simulator), Figure 3 | 0.75 page |
| 8 Results | Table 1, Figures 4–6, real data, sensitivity | 2 pages |
| 9 Discussion, real-world use, limitations | §9–11 | 1 page |
| 10 Conclusion and future work | §12, condensed | 0.25 page |
| Appendix / artefact | Test report summary, full tables, reproducibility | – |

**Candidate venues:**
- ACM EAAMO (Equity and Access in Algorithms, Mechanisms, and Optimization)
- ACM FAccT
- ACM COMPASS
- AAAI (AI for Social Impact track)
- KDD (Applied Data Science)
- Journals: *Computers, Environment and Urban Systems*, *Sustainable Cities and Society*

For a student or workshop paper: NeurIPS/ICML workshops on algorithmic fairness or AI for social good.

## 14. Writing rules for this paper

- **Never claim to beat HPD.** Write "compared with an efficiency-only optimizer that models
  complaint-driven practice".
- **Always pair the semi-synthetic gain with its premise.** Write "when reporting probability rises
  from 35% to 80% across quartiles…".
- **Report costs next to gains** (wasted proactive visits; Q4 waits).
- **Report the real-data result as a finding**, with the minimum-attainable-p explanation.
- **Use "statistically significant" only with Holm-adjusted p.** Report effect sizes with CIs
  first, p-values second.
- **Cite the code and data**, with release tag, commit hash and a Zenodo DOI if possible. Include
  the test report as an artefact.
- **Before submission:**
  - regenerate all results;
  - verify every reference marked without ✔;
  - read Boxer et al. (2025) and Liu et al. (2024) in full;
  - have someone check every number in the text against `results/`.
