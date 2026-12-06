# Kafka topic contracts

Python and Java communicate **only** through these topics. All values are UTF-8 JSON;
all keys are UTF-8 strings. All topics have **1 partition** (single-node research
setup; the per-cycle snapshot covers every NTA, so one task must own all state).

**Clock convention.** Timestamps are epoch milliseconds of NYC *local wall-clock*
time interpreted as UTC (`ts_ms`). This keeps cycle boundaries aligned with local
midnight and avoids DST gaps. The Kafka record timestamp equals the event's `ts_ms`.

| Topic | Key | Producer | Consumer | Cleanup |
|---|---|---|---|---|
| `complaint-events` | `nta_code` (`"__tick__"` for ticks) | Java `ComplaintReplayer` | Java `BacklogApp` | delete |
| `nta-equity` | `nta_code` | Java `EquitySeeder` | Java `BacklogApp` (GlobalKTable) | **compact** |
| `dispatch-requests` | `run_id` | Java `BacklogApp` | Python `optimize.service` | delete |
| `assignments` | `run_id` | Python `optimize.service` | Java `BacklogApp`, Java `ComplaintReplayer` (lockstep) | delete |
| `backlog-log` | `run_id` | Java `BacklogApp` | Python `evaluate` | delete |

---

## `complaint-events`

One record per 311 report, plus a `TICK` at every cycle boundary so stream time
advances deterministically even when no complaints arrive.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "ComplaintEvent",
  "type": "object",
  "required": ["event_type", "ts_ms"],
  "properties": {
    "event_type":   {"enum": ["REPORT", "TICK", "END"]},
    "ts_ms":        {"type": "integer", "description": "created_date (REPORT) or boundary time (TICK)"},
    "unique_key":   {"type": "string"},
    "nta_code":     {"type": "string", "description": "2020 NTA code, e.g. BX0101"},
    "incident_key": {"type": "string", "description": "building identifier (BBL, else normalised address); reports with the same key in an NTA are one open incident"},
    "borough":      {"type": "string"},
    "latitude":     {"type": ["number", "null"]},
    "longitude":    {"type": ["number", "null"]}
  },
  "allOf": [{
    "if": {"properties": {"event_type": {"const": "REPORT"}}},
    "then": {"required": ["unique_key", "nta_code", "incident_key"]}
  }]
}
```

## `nta-equity` (compacted)

```json
{
  "title": "NtaEquity",
  "type": "object",
  "required": ["nta_code", "nta_name", "borough", "households", "renter_households"],
  "properties": {
    "nta_code":          {"type": "string"},
    "nta_name":          {"type": "string"},
    "borough":           {"type": "string"},
    "households":        {"type": "number"},
    "renter_households": {"type": "number"},
    "median_income":     {"type": ["number", "null"], "description": "household-weighted mean of tract median incomes (USD)"},
    "income_quartile":   {"type": ["integer", "null"], "minimum": 1, "maximum": 4, "description": "1 = lowest income; null for non-residential NTAs"}
  }
}
```

## `dispatch-requests`

Emitted by `BacklogApp` every `cycle_hours` of event time. Lists every NTA with open
backlog, enriched with equity data.

```json
{
  "title": "DispatchRequest",
  "type": "object",
  "required": ["run_id", "cycle_id", "cycle_ts_ms", "ntas"],
  "properties": {
    "run_id":      {"type": "string"},
    "cycle_id":    {"type": "integer", "description": "cycle_ts_ms / (cycle_hours * 3600000)"},
    "cycle_ts_ms": {"type": "integer"},
    "ntas": {
      "type": "array",
      "items": {
        "type": "object",
        "required": ["nta_code", "open_incidents", "open_reports", "oldest_open_age_h", "open_incident_ages_h", "arrivals_24h", "arrivals_7d"],
        "properties": {
          "nta_code":             {"type": "string"},
          "income_quartile":      {"type": ["integer", "null"]},
          "renter_households":    {"type": ["number", "null"]},
          "open_incidents":       {"type": "integer"},
          "open_reports":         {"type": "integer"},
          "oldest_open_age_h":    {"type": "number"},
          "open_incident_ages_h": {"type": "array", "items": {"type": "number"}, "description": "age of each open incident (since its first report), oldest first"},
          "arrivals_24h":         {"type": "integer", "description": "reports in the last 24h of event time"},
          "arrivals_7d":          {"type": "integer", "description": "reports in the last 7 days of event time"}
        }
      }
    }
  }
}
```

## `assignments`

Produced by the Python dispatch service in reply to each `dispatch-requests` record.
`reactive` inspections close the oldest open incidents of the NTA; `proactive`
inspections search for unreported incidents (only evaluated on semi-synthetic data).

```json
{
  "title": "Assignment",
  "type": "object",
  "required": ["run_id", "cycle_id", "cycle_ts_ms", "policy", "capacity", "allocations"],
  "properties": {
    "run_id":        {"type": "string"},
    "cycle_id":      {"type": "integer"},
    "cycle_ts_ms":   {"type": "integer"},
    "policy":        {"enum": ["fcfs", "efficiency_lp", "fair_lp", "maxmin_lp"]},
    "demand_source": {"enum": ["raw", "corrected"]},
    "epsilon":       {"type": ["number", "null"]},
    "capacity":      {"type": "integer", "description": "K * C inspections available this cycle"},
    "solver_status": {"type": "string"},
    "objective":     {"type": ["number", "null"]},
    "allocations": {
      "type": "array",
      "items": {
        "type": "object",
        "required": ["nta_code", "reactive", "proactive"],
        "properties": {
          "nta_code":  {"type": "string"},
          "reactive":  {"type": "integer", "minimum": 0},
          "proactive": {"type": "integer", "minimum": 0}
        }
      }
    }
  }
}
```

## `backlog-log`

Evaluation log written by `BacklogApp`: one `SNAPSHOT` per cycle (same payload as the
dispatch request) and one `RESOLUTION` per incident closed by an assignment.

```json
{
  "title": "BacklogLogEntry",
  "type": "object",
  "required": ["type", "run_id", "cycle_id", "ts_ms"],
  "properties": {
    "type":     {"enum": ["SNAPSHOT", "RESOLUTION"]},
    "run_id":   {"type": "string"},
    "cycle_id": {"type": "integer"},
    "ts_ms":    {"type": "integer"},
    "snapshot": {"$ref": "#/$defs/DispatchRequest", "description": "present when type = SNAPSHOT"},
    "nta_code":      {"type": "string"},
    "incident_key":  {"type": "string"},
    "report_ts_ms":  {"type": "array", "items": {"type": "integer"}, "description": "created times of the reports closed (RESOLUTION)"}
  }
}
```
