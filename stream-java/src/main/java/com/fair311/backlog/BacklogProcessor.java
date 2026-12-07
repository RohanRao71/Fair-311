package com.fair311.backlog;

import com.fair311.model.Assignment;
import com.fair311.model.BacklogLogEntry;
import com.fair311.model.DispatchRequest;
import com.fair311.model.NtaSnapshot;
import java.time.Duration;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Map;
import org.apache.kafka.streams.KeyValue;
import org.apache.kafka.streams.processor.PunctuationType;
import org.apache.kafka.streams.processor.api.Processor;
import org.apache.kafka.streams.processor.api.ProcessorContext;
import org.apache.kafka.streams.processor.api.Record;
import org.apache.kafka.streams.state.KeyValueIterator;
import org.apache.kafka.streams.state.KeyValueStore;

/**
 * Maintains per-NTA backlog state and, on an event-time punctuator every cycle, emits a
 * snapshot of all NTAs with open backlog. Assignments close the oldest open incidents.
 *
 * <p>Output records are {@link BacklogLogEntry} keyed by run id: SNAPSHOTs (also routed to
 * {@code dispatch-requests}) and RESOLUTIONs.
 */
public final class BacklogProcessor implements Processor<String, BacklogInput, String, BacklogLogEntry> {
    static final long HOUR_MS = 3_600_000L;
    static final long DAY_MS = 24 * HOUR_MS;
    static final long WEEK_MS = 7 * DAY_MS;

    private final String runId;
    private final long cycleMs;
    private ProcessorContext<String, BacklogLogEntry> context;
    private KeyValueStore<String, NtaState> store;
    private long lastBoundary = Long.MIN_VALUE;

    public BacklogProcessor(String runId, Duration cycle) {
        this.runId = runId;
        this.cycleMs = cycle.toMillis();
    }

    @Override
    public void init(ProcessorContext<String, BacklogLogEntry> context) {
        this.context = context;
        this.store = context.getStateStore(BacklogApp.BACKLOG_STORE);
        // STREAM_TIME schedules are aligned to multiples of the interval since epoch, so with
        // ts_ms = local wall-clock time the boundaries fall at 00:00, 04:00, ... local.
        context.schedule(Duration.ofMillis(cycleMs), PunctuationType.STREAM_TIME, this::punctuate);
    }

    @Override
    public void process(Record<String, BacklogInput> record) {
        switch (record.value()) {
            case BacklogInput.Report r -> onReport(r);
            case BacklogInput.Assigned a -> onAssignment(a.assignment(), record.timestamp());
            case BacklogInput.Control c -> { /* TICK/END only advance stream time */ }
        }
    }

    private void onReport(BacklogInput.Report r) {
        String nta = r.event().ntaCode();
        if (nta == null || r.event().incidentKey() == null) {
            return;
        }
        NtaState s = store.get(nta);
        if (s == null) {
            s = new NtaState(nta);
        }
        if (r.equity() != null) {
            s.incomeQuartile = r.equity().incomeQuartile();
            s.renterHouseholds = r.equity().renterHouseholds();
        }
        s.addReport(r.event().incidentKey(), r.event().tsMs());
        store.put(nta, s);
    }

    private void onAssignment(Assignment a, long ts) {
        if (!runId.equals(a.runId()) || a.allocations() == null) {
            return;
        }
        for (Assignment.Allocation alloc : a.allocations()) {
            if (alloc.reactive() <= 0) {
                continue;
            }
            NtaState s = store.get(alloc.ntaCode());
            if (s == null) {
                continue;
            }
            for (Map.Entry<String, NtaState.OpenIncident> closed : s.closeOldest(alloc.reactive())) {
                BacklogLogEntry res = BacklogLogEntry.resolution(runId, a.cycleId(), a.cycleTsMs(),
                        s.ntaCode, closed.getKey(), closed.getValue().reportTsMs);
                context.forward(new Record<>(runId, res, ts));
            }
            store.put(alloc.ntaCode(), s);
        }
    }

    void punctuate(long streamTime) {
        long boundary = Math.floorDiv(streamTime, cycleMs) * cycleMs;
        if (boundary <= lastBoundary) {
            return;
        }
        lastBoundary = boundary;
        List<NtaSnapshot> ntas = new ArrayList<>();
        List<KeyValue<String, NtaState>> updates = new ArrayList<>();
        try (KeyValueIterator<String, NtaState> it = store.all()) {
            while (it.hasNext()) {
                KeyValue<String, NtaState> kv = it.next();
                NtaState s = kv.value;
                s.pruneArrivals(boundary, WEEK_MS);
                updates.add(KeyValue.pair(kv.key, s));
                if (!s.open.isEmpty()) {
                    ntas.add(snapshotOf(s, boundary));
                }
            }
        }
        updates.forEach(kv -> store.put(kv.key, kv.value));
        ntas.sort(Comparator.comparing(NtaSnapshot::ntaCode));
        DispatchRequest req = new DispatchRequest(runId, boundary / cycleMs, boundary, ntas);
        context.forward(new Record<>(runId, BacklogLogEntry.snapshot(req), boundary));
    }

    static NtaSnapshot snapshotOf(NtaState s, long boundary) {
        List<Double> ages = s.open.values().stream()
                .map(i -> Math.max(0, boundary - i.firstTsMs) / (double) HOUR_MS)
                .sorted(Comparator.reverseOrder())
                .toList();
        int a24 = (int) s.arrivals.stream().filter(t -> t > boundary - DAY_MS && t <= boundary).count();
        int a7 = (int) s.arrivals.stream().filter(t -> t <= boundary).count();
        return new NtaSnapshot(s.ntaCode, s.incomeQuartile, s.renterHouseholds, s.open.size(),
                s.openReports(), ages.isEmpty() ? 0.0 : ages.getFirst(), ages, a24, a7);
    }
}
