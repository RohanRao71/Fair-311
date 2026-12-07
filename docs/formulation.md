# Dispatch formulation

Code: `src/optimize/dispatch_lp.py`. Tests: `tests/test_dispatch_lp.py`.

The dispatcher solves one small LP per cycle (every `stream.cycle_hours` = 4 h of event time),
using the backlog snapshot in a `dispatch-requests` message.

## Data per cycle

| Symbol | Meaning | Source |
|---|---|---|
| *N* | NTAs with open reported incidents | snapshot |
| *q(i)* | income quartile of NTA *i* (1 = lowest); undefined for non-residential NTAs | `nta-equity` join |
| *o_i* | open reported incidents (buildings with an open complaint) | snapshot |
| *a_i* | mean age of NTA *i*'s open incidents, in days | snapshot `open_incident_ages_h` |
| *p_i* | estimated reporting probability | `estimate.underreporting` (previous season) |
| *h_i* | estimated hidden (unreported) open incidents | *h_i = o_i (1 − p_i) / p_i* if demand is corrected, else 0 |
| *w_i* | urgency weight | *w_i = (1 + a_i)^γ*, γ = `wait_weight_power` |
| *M* | inspections available | *M = K · C* (`inspectors` × `capacity_per_inspector`) |
| η | probability a proactive inspection finds a hidden incident | `proactive_hit_rate` |

*h_i* assumes the hidden stock is proportional to the reported stock, in the ratio of
unreported to reported incidents.

## Decision variables

* *x_i ∈ [0, o_i]*: **reactive** inspections. Each closes NTA *i*'s oldest open incident.
* *y_i ∈ [0, h_i]*: **proactive** inspections, i.e. canvassing for unreported incidents.
  These exist only under corrected demand.

## Objective: expected problems resolved, weighted by waiting time

$$\max \sum_{i \in N} w_i \,(x_i + \eta\, y_i)$$

A reactive inspection resolves one known problem. A proactive one resolves η problems in
expectation. Weights grow with age, so the LP prefers older backlogs.

## Constraints

**Capacity**: $\sum_i (x_i + y_i) \le M$.

**Fairness across income quartiles (`fair_lp`).** For quartile *q* let
$S_q = \sum_{i: q(i)=q} (x_i + \eta y_i)$ be the problems served this cycle and
$D_q = \sum_{i: q(i)=q} (o_i + h_i)$ the demand. By Little's law, the expected wait of a
problem in quartile *q* is proportional to queue length over throughput,
$W_q \propto D_q / S_q$. Requiring $\max_q W_q / \min_q W_q \le 1+\varepsilon$ is equivalent to

$$(1+\varepsilon)\, D_r\, S_q \;\ge\; D_q\, S_r \qquad \forall\, q \ne r,$$

which is linear in (*x*, *y*). Only quartiles with $D_q > 0$ take part. NTAs without a quartile
are served but not constrained. ε = 0 equalises the service ratio $S_q / D_q$. A large ε
recovers the efficiency LP. *x* = *y* = 0 is always feasible, so the LP is always feasible.

**Max-min variant (`maxmin_lp`).** This is lexicographic:
1. maximise *t* subject to $S_q \ge t\, D_q$ for all *q*, capacity and bounds;
2. fix *t ≥ t\** and maximise the efficiency objective. This decides how service is spread
   across NTAs *within* each quartile and uses any remaining capacity.

**Efficiency-only LP (`efficiency_lp`)**: no fairness constraints, raw demand.

**FCFS (`fcfs`)**: no LP. Serve the *M* oldest open incidents city-wide.

## Raw vs corrected demand

| | *h_i* | proactive *y_i* | Fairness denominator *D_q* |
|---|---|---|---|
| raw | 0 | none | reported backlog |
| corrected | *o_i (1 − p_i)/p_i* | allowed | reported + estimated hidden |

Under corrected demand, a quartile with low reporting has a larger *D_q*. The fairness
constraint then routes more inspections there: reactive ones first, because they resolve a
sure problem rather than η of one, and proactive ones once its reported backlog is exhausted.

## Integrality

The LP relaxation is solved with HiGHS (CBC as fallback). It is then rounded with a
largest-remainder rule that respects each NTA's bounds and the capacity: first *x*, then *y*
with the remaining budget. Rounding can violate the fairness ratio by at most one inspection
per NTA per cycle.

## Properties checked by the toy tests

* Efficiency LP serves the highest-weight NTA first.
* With equal demand, ε = 0 splits 50/50; ε = 0.5 gives at most 1.5× more service to the
  favoured quartile (4/6).
* Max-min equalises quartile service ratios, then gives each quartile's share to its
  highest-weight NTA.
* Corrected demand (*p* = 0.5 for the Q1 NTA) moves the ε = 0 split from 5/5 to 7/3.
* Proactive inspections are used only when reported backlog is exhausted and demand is corrected.
