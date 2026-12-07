package com.fair311.backlog;

import static com.fair311.backlog.TopologyFixture.CYCLE;
import static com.fair311.backlog.TopologyFixture.H;
import static com.fair311.backlog.TopologyFixture.T0;
import static com.fair311.backlog.TopologyFixture.nta;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.fair311.model.BacklogLogEntry;
import com.fair311.model.DispatchRequest;
import com.fair311.model.NtaEquity;
import com.fair311.model.NtaSnapshot;
import com.fair311.serde.Schemas;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.function.Consumer;
import org.apache.kafka.streams.test.TestRecord;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

/**
 * Verification of the Kafka Streams topology semantics beyond the Python-parity scenario:
 * event-time punctuation, the GlobalKTable join, the sliding arrival windows, late events,
 * conservation, determinism and the JSON contracts of every output record.
 */
class BacklogTopologyTest {
    @TempDir
    Path stateDir;

    TopologyFixture f;

    @BeforeEach
    void setUp() {
        f = new TopologyFixture(stateDir);
        f.seedEquity();
    }

    @AfterEach
    void tearDown() {
        f.close();
    }

    // ------------------------------------------------------------------ punctuation
    @Test
    void punctuatesOnEventTimeNotWallClock() {
        f.tick(T0);
        f.report("BX0101", "A", T0 + H);
        f.driver.advanceWallClockTime(java.time.Duration.ofDays(30)); // wall clock alone emits nothing
        assertEquals(1, f.requests.readValuesToList().size());
        f.tick(T0 + CYCLE);
        assertEquals(T0 + CYCLE, f.requests.readValuesToList().getFirst().cycleTsMs());
    }

    @Test
    void reportAtBoundaryBelongsToNextCycle() {
        f.tick(T0);
        f.tick(T0 + CYCLE);
        f.report("BX0101", "A", T0 + CYCLE); // same timestamp as the boundary, after its TICK
        f.tick(T0 + 2 * CYCLE);
        List<DispatchRequest> out = f.requests.readValuesToList();
        assertTrue(out.get(1).ntas().isEmpty());
        assertEquals(1, nta(out.get(2), "BX0101").openIncidents());
    }

    @Test
    void duplicateTickDoesNotEmitDuplicateSnapshot() {
        f.tick(T0);
        f.tick(T0 + CYCLE);
        f.tick(T0 + CYCLE);
        assertEquals(2, f.requests.readValuesToList().size());
    }

    // ------------------------------------------------------------------ join
    @Test
    void equityUpdateIsPickedUpByLaterReports() {
        f.tick(T0);
        f.report("BX0101", "A", T0 + H);
        f.equity.pipeInput("BX0101", new NtaEquity("BX0101", "Mott Haven", "Bronx", 1200, 1100, 31000.0, 2));
        f.report("BX0101", "B", T0 + 2 * H);
        f.tick(T0 + CYCLE);
        NtaSnapshot bx = nta(f.requests.readValuesToList().getLast(), "BX0101");
        assertEquals(2, bx.incomeQuartile());
        assertEquals(1100.0, bx.renterHouseholds());
    }

    // ------------------------------------------------------------------ windows
    @Test
    void arrivalWindowsSlideWithEventTime() {
        f.tick(T0);
        f.report("BX0101", "A", T0 + H);
        f.report("BX0101", "B", T0 + 2 * H);
        for (long b = T0 + CYCLE; b <= T0 + 8 * 24 * H; b += CYCLE) {
            f.tick(b);
        }
        List<DispatchRequest> out = f.requests.readValuesToList();
        NtaSnapshot day0 = nta(out.get(1), "BX0101");                      // boundary T0 + 4h
        NtaSnapshot day2 = nta(out.get((int) (48 * H / CYCLE)), "BX0101");  // T0 + 48h
        NtaSnapshot day8 = nta(out.getLast(), "BX0101");                   // T0 + 8 days
        assertEquals(2, day0.arrivals24h());
        assertEquals(0, day2.arrivals24h());
        assertEquals(2, day2.arrivals7d());
        assertEquals(0, day8.arrivals7d());
        assertEquals(2, day8.openIncidents()); // windows prune arrivals, never the open backlog
    }

    // ------------------------------------------------------------------ late events
    @Test
    void lateReportIsKeptWithItsOwnAgeAndDoesNotRewindTime() {
        f.tick(T0);
        f.tick(T0 + CYCLE);
        f.report("BX0101", "A", T0 + H); // arrives after the T0+4h snapshot was emitted
        f.tick(T0 + 2 * CYCLE);
        List<DispatchRequest> out = f.requests.readValuesToList();
        assertEquals(3, out.size());                      // no re-emission of the past snapshot
        assertTrue(out.get(1).ntas().isEmpty());           // emitted snapshots are never revised
        NtaSnapshot bx = nta(out.get(2), "BX0101");
        assertEquals(List.of(7.0), bx.openIncidentAgesH()); // age from its own event time
    }

    @Test
    void lateAssignmentStillClosesBacklog() {
        f.tick(T0);
        f.report("BX0101", "A", T0 + H);
        f.tick(T0 + CYCLE);
        f.tick(T0 + 2 * CYCLE);
        f.assign(T0 + CYCLE, "BX0101", 1); // decision for an earlier cycle arrives late
        f.tick(T0 + 3 * CYCLE);
        List<DispatchRequest> out = f.requests.readValuesToList();
        assertTrue(out.getLast().ntas().isEmpty());
    }

    // ------------------------------------------------------------------ invariants
    @Test
    void reportsAreConservedAcrossOpenAndResolved() {
        f.tick(T0);
        String[] buildings = {"A", "B", "A", "C", "D", "B", "E"};
        for (int i = 0; i < buildings.length; i++) {
            f.report(i % 2 == 0 ? "BX0101" : "MN0101", buildings[i], T0 + (i + 1) * H / 2);
        }
        f.tick(T0 + CYCLE);
        f.assign(T0 + CYCLE, "BX0101", 2);
        f.assign(T0 + CYCLE, "MN0101", 10); // more than open: closes all, never goes negative
        f.tick(T0 + 2 * CYCLE);
        List<BacklogLogEntry> entries = f.log.readValuesToList();
        long resolvedReports = entries.stream().filter(e -> e.type() == BacklogLogEntry.Type.RESOLUTION)
                .mapToLong(e -> e.reportTsMs().size()).sum();
        DispatchRequest last = entries.getLast().snapshot();
        long openReports = last.ntas().stream().mapToLong(NtaSnapshot::openReports).sum();
        assertEquals(buildings.length, resolvedReports + openReports);
        assertTrue(last.ntas().stream().allMatch(n -> n.openIncidents() > 0 && n.openReports() >= n.openIncidents()));
    }

    // ------------------------------------------------------------------ determinism & contracts
    static void scenario(TopologyFixture x) {
        x.tick(T0);
        x.report("BX0101", "A", T0 + H);
        x.report("BX0101", "A", T0 + 2 * H);
        x.report("MN0101", "C", T0 + 3 * H);
        x.report("XX9999", "Z", T0 + 3 * H);
        x.tick(T0 + CYCLE);
        x.assign(T0 + CYCLE, "BX0101", 1);
        x.report("BX0101", "B", T0 + 5 * H);
        x.tick(T0 + 2 * CYCLE);
    }

    static List<String> rawOutput(Path dir, Consumer<TopologyFixture> inputs) {
        try (TopologyFixture x = new TopologyFixture(dir)) {
            x.seedEquity();
            inputs.accept(x);
            List<String> out = new ArrayList<>();
            for (TestRecord<String, String> r : x.rawLog.readRecordsToList()) {
                out.add(r.timestamp() + " " + r.key() + " " + r.value());
            }
            return out;
        }
    }

    @Test
    void replayIsDeterministic(@TempDir Path a, @TempDir Path b) {
        List<String> first = rawOutput(a, BacklogTopologyTest::scenario);
        List<String> second = rawOutput(b, BacklogTopologyTest::scenario);
        assertFalse(first.isEmpty());
        assertEquals(first, second);
    }

    @Test
    void everyOutputRecordMatchesItsJsonSchema() {
        scenario(f);
        List<String> log = f.rawLog.readValuesToList();
        List<String> reqs = f.rawRequests.readValuesToList();
        assertFalse(log.isEmpty());
        assertFalse(reqs.isEmpty());
        for (String json : log) {
            assertEquals(java.util.Set.of(), Schemas.errors("backlog-log", json), json);
        }
        for (String json : reqs) {
            assertEquals(java.util.Set.of(), Schemas.errors("dispatch-request", json), json);
        }
    }
}
