package com.fair311.backlog;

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

/** A {@link TopologyTestDriver} around {@link BacklogApp} with typed input/output topics and helpers. */
final class TopologyFixture implements AutoCloseable {
    static final String RUN = "test-run";
    static final long H = 3_600_000L;
    static final long T0 = 1_704_067_200_000L; // 2024-01-01T00:00 (local wall clock as UTC)
    static final long CYCLE = 4 * H;

    final TopologyTestDriver driver;
    final TestInputTopic<String, ComplaintEvent> events;
    final TestInputTopic<String, NtaEquity> equity;
    final TestInputTopic<String, Assignment> assignments;
    final TestOutputTopic<String, DispatchRequest> requests;
    final TestOutputTopic<String, BacklogLogEntry> log;
    /** Raw JSON of every output record, for schema validation and determinism checks. */
    final TestOutputTopic<String, String> rawLog;
    final TestOutputTopic<String, String> rawRequests;

    TopologyFixture(Path stateDir) {
        Properties p = new Properties();
        p.put(StreamsConfig.APPLICATION_ID_CONFIG, "test");
        p.put(StreamsConfig.BOOTSTRAP_SERVERS_CONFIG, "dummy:9092");
        p.put(StreamsConfig.STATE_DIR_CONFIG, stateDir.toString());
        driver = new TopologyTestDriver(BacklogApp.buildTopology(RUN, Duration.ofMillis(CYCLE)), p);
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
        rawLog = driver.createOutputTopic(Topics.BACKLOG_LOG, str.deserializer(), str.deserializer());
        rawRequests = driver.createOutputTopic(Topics.DISPATCH_REQUESTS, str.deserializer(), str.deserializer());
    }

    void seedEquity() {
        equity.pipeInput("BX0101", new NtaEquity("BX0101", "Mott Haven", "Bronx", 1200, 1000, 30000.0, 1));
        equity.pipeInput("MN0101", new NtaEquity("MN0101", "Financial District", "Manhattan", 2500, 2000, 200000.0, 4));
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

    @Override
    public void close() {
        driver.close();
    }
}
