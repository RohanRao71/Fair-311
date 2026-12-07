# Streaming topology

Code: `stream-java/src/main/java/com/fair311/`. Tests: `BacklogAppTest` (TopologyTestDriver).
Message contracts: [schemas.md](schemas.md).

## End-to-end loop

```mermaid
flowchart LR
    subgraph Java
        R[ComplaintReplayer<br/>created_date order,<br/>TICK every 4h]
        S[EquitySeeder]
        B[BacklogApp<br/>Kafka Streams]
    end
    subgraph Python
        D[optimize.service<br/>estimate + LP]
        E[evaluate<br/>metrics]
    end
    R -- complaint-events<br/>key nta_code --> B
    S -- nta-equity<br/>compacted --> B
    B -- dispatch-requests<br/>key run_id --> D
    D -- assignments<br/>key run_id --> B
    D -. assignments<br/>lockstep .-> R
    B -- backlog-log --> E
```

## BacklogApp topology

```mermaid
flowchart TD
    CE[(complaint-events)] --> SPLIT{split: event_type}
    SPLIT -- REPORT --> J[leftJoin GlobalKTable<br/>nta-equity-store<br/>by nta_code]
    SPLIT -- TICK / END --> C[mapValues → Control]
    EQ[(nta-equity)] --> GT[GlobalKTable<br/>nta-equity-store]
    GT -.-> J
    AS[(assignments)] --> A[mapValues → Assigned]
    J --> M[merge]
    C --> M
    A --> M
    M --> P["process: BacklogProcessor<br/>state: backlog-store (RocksDB)<br/>punctuator: STREAM_TIME every 4h"]
    P --> BL[(backlog-log<br/>SNAPSHOT + RESOLUTION)]
    P --> F{filter SNAPSHOT}
    F --> DR[(dispatch-requests)]
```

### State (`backlog-store`, key = NTA code, JSON value `NtaState`)

* `open`: insertion-ordered map from building (`incident_key`) to the timestamps of its open
  reports. A repeat report joins the building's open incident. A report after the incident
  was closed opens a new one.
* `arrivals`: report timestamps in the last 7 days of event time, pruned at each snapshot.
* `income_quartile`, `renter_households`: taken from the GlobalKTable join.

### Processing

| Input | Effect |
|---|---|
| REPORT | update the NTA's state |
| TICK / END | none; only advances stream time |
| Assignment for this `run_id` | for each allocation, close the `reactive` oldest open incidents and forward a RESOLUTION per incident |
| Punctuator (stream time crosses a multiple of 4h) | for boundary *b*, emit one SNAPSHOT listing every NTA with open backlog: open incidents and reports, incident ages at *b* (oldest first), arrivals in (*b*−24h, *b*] and (*b*−7d, *b*] |

### Time and determinism

* Record timestamp = event time (`ts_ms`: NYC wall-clock time read as UTC). Stream-time
  punctuations are aligned to multiples of the interval since the epoch, so boundaries
  fall at 00:00, 04:00, … local time.
* The replayer sends a **TICK** at every boundary before any complaint at or after it. That
  advances stream time even in quiet periods, so a snapshot is emitted every cycle, including
  empty ones. Kafka Streams processes the TICK and then runs the punctuator.
* **Lockstep** (`replay --lockstep`): after each TICK the replayer waits for that cycle's
  assignment. Each snapshot then reflects all earlier assignments and no later complaints,
  so runs are reproducible. Without lockstep, the replay speed-up decides how far
  assignments lag.
* All topics have one partition, so one task owns all NTAs and one snapshot covers the city.

### Resetting between experiment runs

`evaluate.kafka_runner` deletes and recreates `complaint-events`, `dispatch-requests`,
`assignments` and `backlog-log` (`common.kafka_admin reset`). It starts BacklogApp with a
fresh `application.id` (`fair311-backlog-<run_id>`) and `--reset`, which calls
`KafkaStreams.cleanUp()` on a new state directory. `nta-equity` is kept: it is static and
compacted.

### Python mirror

`src/evaluate/simulator.py` re-implements the same semantics in-process for fast parameter
sweeps without a broker. `tests/test_simulator.py` and `BacklogAppTest.java` run the same
scenario with the same expected values. **Change both sides together.**
