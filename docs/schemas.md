# Kafka topic contracts

Python and Java communicate **only** through these topics. All values are UTF-8 JSON;
all keys are UTF-8 strings. All topics have **1 partition** (single-node research
setup; the per-cycle snapshot covers every NTA, so one task must own all state).

**The machine-readable contracts are the JSON Schemas (draft 2020-12) in [`schemas/`](../schemas).**
They are the single source of truth: both sides validate against them in their tests
(`tests/test_contracts.py` with `jsonschema`; `SchemaContractTest` and
`BacklogTopologyTest.everyOutputRecordMatchesItsJsonSchema` with networknt). When you change a
message, change the schema first, then both sides, and keep the fixtures in the two test files identical.

**Clock convention.** Timestamps are epoch milliseconds of NYC *local wall-clock*
time interpreted as UTC (`ts_ms`). This keeps cycle boundaries aligned with local
midnight and avoids DST gaps. The Kafka record timestamp equals the event's `ts_ms`.

**Absent fields** are omitted, never written as `null`, unless the schema allows `null`
(e.g. `income_quartile` of a non-residential NTA).

| Topic | Schema | Key | Producer | Consumer | Cleanup |
|---|---|---|---|---|---|
| `complaint-events` | [complaint-event](../schemas/complaint-event.schema.json) | `nta_code` (`"__tick__"` for ticks) | Java `ComplaintReplayer` | Java `BacklogApp` | delete |
| `nta-equity` | [nta-equity](../schemas/nta-equity.schema.json) | `nta_code` | Java `EquitySeeder` | Java `BacklogApp` (GlobalKTable) | **compact** |
| `dispatch-requests` | [dispatch-request](../schemas/dispatch-request.schema.json) | `run_id` | Java `BacklogApp` | Python `optimize.service`, dashboard | delete |
| `assignments` | [assignment](../schemas/assignment.schema.json) | `run_id` | Python `optimize.service`, dashboard | Java `BacklogApp`, Java `ComplaintReplayer` (lockstep) | delete |
| `backlog-log` | [backlog-log](../schemas/backlog-log.schema.json) | `run_id` | Java `BacklogApp` | Python `evaluate` | delete |

---

## `complaint-events`

One record per 311 report, plus a `TICK` at every cycle boundary so stream time advances
deterministically even when no complaints arrive, and a final `END`.

```json
{"event_type": "REPORT", "ts_ms": 1727743495000, "unique_key": "62626908",
 "nta_code": "MN1002", "incident_key": "1019400003"}
{"event_type": "TICK", "ts_ms": 1727755200000}
```

`incident_key` identifies the building (BBL, else normalised address): reports with the same key
in an NTA are one open incident. `REPORT` requires `unique_key`, `nta_code` and `incident_key`.

## `nta-equity` (compacted)

```json
{"nta_code": "BK0101", "nta_name": "Greenpoint", "borough": "Brooklyn", "households": 19771,
 "renter_households": 16214, "median_income": 129172.29, "income_quartile": 4}
```

`income_quartile` is 1 (lowest income) to 4, or `null` for non-residential NTAs; `median_income` is
the household-weighted mean of tract median incomes (USD).

## `dispatch-requests`

Emitted by `BacklogApp` every `cycle_hours` of event time. Lists every NTA with open backlog
(`open_incidents >= 1`), enriched with equity data.

```json
{"run_id": "r1", "cycle_id": 120102, "cycle_ts_ms": 1736726400000, "ntas": [
  {"nta_code": "BX0101", "income_quartile": 1, "renter_households": 1000.0, "open_incidents": 2,
   "open_reports": 3, "oldest_open_age_h": 3.0, "open_incident_ages_h": [3.0, 1.0],
   "arrivals_24h": 3, "arrivals_7d": 3}]}
```

`cycle_id = cycle_ts_ms / (cycle_hours * 3600000)`; `open_incident_ages_h` is the age of each open
incident since its first report, oldest first; `arrivals_*` count reports in the last 24 h / 7 days
of event time.

## `assignments`

Produced by the dispatch service in reply to each `dispatch-requests` record. `reactive`
inspections close the oldest open incidents of the NTA; `proactive` inspections search for
unreported incidents (only evaluated on semi-synthetic data).

```json
{"run_id": "r1", "cycle_id": 120102, "cycle_ts_ms": 1736726400000, "policy": "fair_lp",
 "demand_source": "corrected", "epsilon": 0.1, "capacity": 140, "solver_status": "optimal",
 "objective": 3.25, "allocations": [{"nta_code": "BX0101", "reactive": 2, "proactive": 0}]}
```

`policy` is one of `fcfs`, `efficiency_lp`, `fair_lp`, `maxmin_lp`; allocations are non-negative.

## `backlog-log`

Evaluation log written by `BacklogApp`: one `SNAPSHOT` per cycle (same payload as the dispatch
request, in `snapshot`) and one `RESOLUTION` per incident closed by an assignment (`nta_code`,
`incident_key`, `report_ts_ms` = created times of the reports closed).

```json
{"type": "RESOLUTION", "run_id": "r1", "cycle_id": 7, "ts_ms": 100, "nta_code": "BX0101",
 "incident_key": "A", "report_ts_ms": [1, 2]}
```

The schema embeds the dispatch-request schema in `$defs.DispatchRequest`; a test on each side
checks that the copy equals `dispatch-request.schema.json`.
