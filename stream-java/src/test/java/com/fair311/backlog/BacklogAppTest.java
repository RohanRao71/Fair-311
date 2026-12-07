package com.fair311.backlog;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.fair311.Topics;
import com.fair311.model.Assignment;
import com.fair311.model.BacklogLogEntry;
import com.fair311.model.ComplaintEvent;
import com.fair311.model.DispatchRequest;
import com.fair311.model.NtaEquity;
import com.fair311.model.NtaSnapshot;
import com.fair311.serde.JsonSerde;
import java.nio.file.Path;
import java.time.Duration;
import java.util.List;
import java.util.Properties;
import org.apache.kafka.common.serialization.Serdes;
import org.apache.kafka.streams.StreamsConfig;
import org.apache.kafka.streams.TestInputTopic;
import org.apache.kafka.streams.TestOutputTopic;
import org.apache.kafka.streams.TopologyTestDriver;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

/**
 * Scenario shared with tests/test_simulator.py (same inputs, same expected values), so the
 * Python in-process simulator and the Kafka Streams topology are checked for parity.
 */
class BacklogAppTest {
    static final String RUN = "test-run";
    static final long H = 3_600_000L;
    static final long T0 = 1_704_067_200_000L; // 2024-01-01T00:00 (local wall clock as UTC)
    static final long CYCLE = 4 * H;

    @TempDir
    Path stateDir;

    TopologyTestDriver driver;
    TestInputTopic<String, ComplaintEvent> events;
    TestInputTopic<String, NtaEquity> equity;
    TestInputTopic<String, Assignment> assignments;
    TestOutputTopic<String, DispatchRequest> requests;
    TestOutputTopic<String, BacklogLogEntry> log;

    @BeforeEach
    void setUp() {
        Properties p = new Properties();
        p.put(StreamsConfig.APPLICATION_ID_CONFIG, "test");
        p.put(StreamsConfig.BOOTSTRAP_SERVERS_CONFIG, "dummy:9092");
        p.put(StreamsConfig.STATE_DIR_CONFIG, stateDir.toString());
        driver = new TopologyTestDriver(BacklogApp.buildTopology(RUN, Duration.ofHours(4)), p);
        var str = Serdes.String();
        events = driver.createInputTopic(Topics.COMPLAINT_EVENTS, str.serializer(),
                JsonSerde.of(ComplaintEvent.class).serializer());
        equity = driver.createInputTopic(Topics.NTA_EQUITY, str.serializer(), JsonSerde.of(NtaEquity.class).serializer());
        assignments = driver.createInputTopic(Topics.ASSIGNMENTS, str.serializer(),
                JsonSerde.of(Assignment.class).serializer());
        requests = driver.createOutputTopic(Topics.DISPATCH_REQUESTS, str.deserializer(),
                JsonSerde.of(DispatchRequest.class).deserializer());
        log = driver.createOutputTopic(Topics.BACKLOG_LOG, str.deserializer(),
                JsonSerde.of(BacklogLogEntry.class).deserializer());

        equity.pipeInput("BX0101", new NtaEquity("BX0101", "Mott Haven", "Bronx", 1200, 1000, 30000.0, 1));
        equity.pipeInput("MN0101", new NtaEquity("MN0101", "Financial District", "Manhattan", 2500, 2000, 200000.0, 4));
    }

    @AfterEach
    void tearDown() {
        driver.close();
    }

    void report(String nta, String building, long ts) {
        events.pipeInput(nta, new ComplaintEvent(ComplaintEvent.EventType.REPORT, ts, nta + "-" + ts, nta, building,
                null, null, null), ts);
    }

    void tick(long ts) {
        events.pipeInput(ComplaintEvent.TICK_KEY, ComplaintEvent.tick(ts), ts);
    }

    void assign(long cycleTs, String nta, int reactive) {
        assignments.pipeInput(RUN, new Assignment(RUN, cycleTs / CYCLE, cycleTs, "fcfs", "raw", null, 10, "ok", null,
                List.of(new Assignment.Allocation(nta, reactive, 0))), cycleTs);
    }

    static NtaSnapshot nta(DispatchRequest r, String code) {
        return r.ntas().stream().filter(n -> n.ntaCode().equals(code)).findFirst().orElseThrow();
    }

    /** Inputs of the shared scenario up to the second boundary. */
    void scenarioFirstCycle() {
        tick(T0);
        report("BX0101", "A", T0 + H);
        report("BX0101", "A", T0 + 2 * H);
        report("BX0101", "B", T0 + 3 * H);
        report("MN0101", "C", T0 + 3 * H + H / 2);
        tick(T0 + CYCLE);
    }

    @Test
    void emitsSnapshotAtEveryBoundaryIncludingEmptyOnes() {
        scenarioFirstCycle();
        List<DispatchRequest> out = requests.readValuesToList();
        assertEquals(2, out.size());
        assertEquals(T0 / CYCLE, out.get(0).cycleId());
        assertTrue(out.get(0).ntas().isEmpty());
        assertEquals(T0 + CYCLE, out.get(1).cycleTsMs());
        assertEquals(RUN, out.get(1).runId());
    }

    @Test
    void snapshotGroupsRepeatReportsIntoIncidentsAndJoinsEquity() {
        scenarioFirstCycle();
        DispatchRequest r = requests.readValuesToList().get(1);
        assertEquals(2, r.ntas().size());
        NtaSnapshot bx = nta(r, "BX0101");
        assertEquals(2, bx.openIncidents());
        assertEquals(3, bx.openReports());
        assertEquals(List.of(3.0, 1.0), bx.openIncidentAgesH());
        assertEquals(3.0, bx.oldestOpenAgeH());
        assertEquals(3, bx.arrivals24h());
        assertEquals(3, bx.arrivals7d());
        assertEquals(1, bx.incomeQuartile());
        assertEquals(1000.0, bx.renterHouseholds());
        NtaSnapshot mn = nta(r, "MN0101");
        assertEquals(List.of(0.5), mn.openIncidentAgesH());
        assertEquals(4, mn.incomeQuartile());
    }

    @Test
    void assignmentClosesOldestIncidentAndLogsResolution() {
        scenarioFirstCycle();
        assign(T0 + CYCLE, "BX0101", 1);
        report("BX0101", "A", T0 + 5 * H); // building A closed -> new incident
        tick(T0 + 2 * CYCLE);

        List<BacklogLogEntry> entries = log.readValuesToList();
        List<BacklogLogEntry> res = entries.stream().filter(e -> e.type() == BacklogLogEntry.Type.RESOLUTION).toList();
        assertEquals(1, res.size());
        assertEquals("A", res.getFirst().incidentKey());
        assertEquals(List.of(T0 + H, T0 + 2 * H), res.getFirst().reportTsMs());
        assertEquals((T0 + CYCLE) / CYCLE, res.getFirst().cycleId());
        assertEquals(3, entries.stream().filter(e -> e.type() == BacklogLogEntry.Type.SNAPSHOT).count());

        List<DispatchRequest> reqs = requests.readValuesToList();
        NtaSnapshot bx = nta(reqs.get(2), "BX0101");
        assertEquals(2, bx.openIncidents());
        assertEquals(List.of(5.0, 3.0), bx.openIncidentAgesH()); // B (t0+3h), new A (t0+5h)
        assertEquals(4, bx.arrivals24h());
    }

    @Test
    void ignoresAssignmentsOfOtherRuns() {
        scenarioFirstCycle();
        assignments.pipeInput("other", new Assignment("other", (T0 + CYCLE) / CYCLE, T0 + CYCLE, "fcfs", "raw", null,
                10, "ok", null, List.of(new Assignment.Allocation("BX0101", 5, 0))), T0 + CYCLE);
        tick(T0 + 2 * CYCLE);
        assertTrue(log.readValuesToList().stream().noneMatch(e -> e.type() == BacklogLogEntry.Type.RESOLUTION));
        assertEquals(2, nta(requests.readValuesToList().get(2), "BX0101").openIncidents());
    }

    @Test
    void unknownNtaHasNullQuartileAndOldArrivalsArePruned() {
        tick(T0);
        report("XX9999", "Z", T0 + H);
        tick(T0 + 8 * 24 * H);
        DispatchRequest r = requests.readValuesToList().getLast();
        NtaSnapshot x = nta(r, "XX9999");
        assertNull(x.incomeQuartile());
        assertEquals(0, x.arrivals7d());
        assertEquals(8 * 24 - 1.0, x.oldestOpenAgeH());
    }
}
