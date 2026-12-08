# Under-reporting estimator

Code: `src/estimate/underreporting.py` (estimators), `src/estimate/synthetic.py`
(semi-synthetic generator), `src/estimate/validate.py` (validation). Run with
`make estimate` and `uv run python -m estimate.validate`.

## Problem

Dispatch sees **reports**, but need is driven by **incidents** (a building without heat).
For NTA *i* with *I_i* true incidents and per-incident reporting probability *p_i*, the
observed incident count is ≈ *p_i I_i*. Counts per household cannot separate *I_i*
(need) from *p_i* (propensity to call). The motivation notebook shows why this matters here:
low-income NTAs file 3.3× more complaints per renter household than high-income ones, which
could reflect far more problems, higher reporting, or both.

## Incidents

Reports are grouped into incidents by building (`incident_key` = BBL, else normalised
borough+address) with a chaining rule: consecutive reports ≤ `incident_gap_days` (3) apart
belong to the same incident (`src/common/incidents.py`). 2023-25: 514,871 reports → 216,421
incidents (2.38 reports per incident).

## Repeat-report identification

Following the duplicate-report idea used to quantify spatial under-reporting in resident
crowdsourcing (e.g. Liu, Bhandaram & Garg, *Nature Computational Science*, 2024), we treat
the number of reports *N* an incident receives as a draw from a count distribution. We only
observe incidents with *N ≥ 1*, but the shape of the observed histogram identifies
P(*N* = 0) under a parametric model:

| Model | Observed likelihood (N ≥ 1) | P(unreported) |
|---|---|---|
| ZT-Poisson | Poisson(*n*; μ_i) / (1 − e^{−μ_i}) | e^{−μ_i} |
| ZT-NegBin | NB(*n*; μ_i, k) / (1 − (k/(k+μ_i))^k) | (k/(k+μ_i))^k |

* Per-NTA mean μ_i; the NB dispersion *k* is shared by all NTAs and estimated by profile
  likelihood (vectorised golden-section search over μ_i inside a bounded search over log k).
* **Partial pooling.** Each NTA's histogram gets `shrinkage_prior_incidents` (30) extra
  pseudo-incidents, distributed like its income quartile's histogram. This is an
  empirical-Bayes-style prior that stabilises small NTAs.
* Counts above `max_reports_per_incident` (30) are censored into the last bin.
* Estimates: p̂_i = 1 − P̂(unreported), Î_i = observed incidents_i / p̂_i.

### Baselines

* **raw**: Î_i = observed incidents (p = 1).
* **quartile_normalised**: complaints per renter household rescaled so that every income
  quartile has the city-wide rate (within-quartile variation kept). This attributes *all*
  between-quartile differences to reporting, i.e. it assumes equal true need across quartiles.

## Semi-synthetic validation

Real structure: the 197 quartiled NTAs, renter households, real 2024-25 onset timing,
and the real geography of problems. True rate_i = observed incidents_i / renter HH_i / p_q,
so low-income NTAs keep their higher true problem rates. Known reporting probabilities
p_q = (0.35, 0.50, 0.65, 0.80) for Q1..Q4, with NTA-level logit noise (sd 0.3, drawn once
from the fixed seed, so all replicates share the same true NTA probabilities). Three
reporting processes, each calibrated so P(N ≥ 1) = p_i:

* `poisson`: N ~ Poisson(−ln(1 − p))
* `negbin`: N ~ NB(μ, k = 1.5)
* `hurdle`: reported w.p. p, then 1 + Poisson(1.2) reports, *identical* in every quartile.
  Both models are misspecified here, and the count shape carries no information about p.

20 replicates per scenario. Bias in quartile total incidents, mean ± sd
(`reports/estimator_validation.csv`, `reports/figures/estimator_validation.png`):

| Process | Method | Q1 | Q2 | Q3 | Q4 |
|---|---|---|---|---|---|
| poisson | raw | −65% | −52% | −36% | −21% |
| | quartile-normalised | −76% | −50% | −35% | +53% |
| | ZT-Poisson | **0%** | **0%** | **0%** | **0%** |
| | ZT-NegBin | +2% | +2% | +1% | +1% |
| negbin | raw | −65% | −52% | −37% | −21% |
| | quartile-normalised | −76% | −50% | −35% | +53% |
| | ZT-Poisson | −34% | −31% | −26% | −18% |
| | ZT-NegBin | **0%** | **0%** | **0%** | **0%** |
| hurdle | raw | −65% | −52% | −37% | −21% |
| | quartile-normalised | −76% | −50% | −35% | +53% |
| | ZT-Poisson | −59% | −43% | −25% | −6% |
| | ZT-NegBin | −58% | −43% | −24% | −5% |

All standard deviations across replicates are ≤ 1.2 percentage points. NTA-level mean
absolute error for ZT-NegBin is 4–5% when it is correctly specified.

**Reading.**
1. Raw counts under-state need most where reporting is lowest (Q1 −65% vs Q4 −21%). That
   disparity is exactly what count-driven dispatch inherits.
2. The repeat-report estimators remove it **when the count model is right**. ZT-NegBin is
   robust to Poisson data (it nests Poisson as k → ∞). ZT-Poisson is not robust to
   overdispersion.
3. When reporting is a hurdle unrelated to repeat intensity, the estimators correct only
   part of the gap and still leave Q1 most under-counted. Identification rests on the
   assumption that **an NTA's propensity to file the first report and to file repeats move
   together**.
4. The quartile-normalised baseline is wrong whenever true need differs by income. Here
   it over-corrects Q4 by +53% and pushes Q1 further down.

## Real data (2023-24, 2024-25)

| Method | implied p, Q1 | Q2 | Q3 | Q4 |
|---|---|---|---|---|
| ZT-Poisson (2024-25) | 0.85 | 0.80 | 0.78 | 0.76 |
| ZT-NegBin | *degenerate:* k hits its lower bound 0.05, p ≈ 0.06 everywhere | | | |

* **ZT-NegBin is not identified on the real data.** Report counts per incident are
  extremely heavy-tailed: large buildings generate dozens of calls. The profile likelihood
  drives k → 0, where P(N = 0) → 1. The code logs a warning when k is at a bound. Dispatch
  therefore uses `zt_poisson` on real data and `zt_negbin` on semi-synthetic data
  (`estimate.method_for_dispatch` in `config.yaml`).
* ZT-Poisson implies *higher* reporting in low-income NTAs, because their incidents
  attract more repeat calls (2.5 vs 2.1).

## Building-size check (`uv run python -m estimate.building_size`)

Larger buildings have more potential callers, so they get more repeat reports, and low-income
NTAs have larger buildings. To find out how much of the gradient above is building size, we
join each incident to its residential units in MapPLUTO (99.6% matched), fit ZT-Poisson
separately within unit bands (1–5, 6–19, 20–49, 50–99, 100+), and re-weight each quartile to
the city-wide band mix (`results/building_size_check.csv`, 2024-25):

| | Q1 | Q2 | Q3 | Q4 | Q1 − Q4 |
|---|---|---|---|---|---|
| median units per incident | 38 | 32 | 24 | 24 | |
| raw implied p | 0.866 | 0.841 | 0.826 | 0.797 | 6.9 pp |
| size-standardised p | 0.816 | 0.795 | 0.799 | 0.766 | 5.0 pp |

* About **30% of the gap is building size**: standardising shrinks Q1 − Q4 from 6.9 to 5.0 pp.
* **The rest is not.** Within every band Q1 still reports at least as much as Q4 (for example
  0.546 vs 0.519 for 1–5 units, 0.946 vs 0.882 for 100+). After this check, the finding that
  low-income NTAs do not under-report heat problems still holds.
* p rises steeply with size (about 0.52 for 1–5 units, 0.94 for 100+). This is expected: a
  building with more households has more chances that someone calls.

## Limitations and next steps

* **Building size** is now checked by stratifying, not modelled in the estimator. A per-building
  model with log(units) as an offset could also fix the NB degeneracy; it is not done.
* Incident grouping by a fixed gap merges back-to-back outages and splits long ones.
* The estimators identify P(N = 0) only through functional form. The hurdle scenario
  shows the cost when that form is wrong. Treat corrected demand as a sensitivity analysis,
  not ground truth.
