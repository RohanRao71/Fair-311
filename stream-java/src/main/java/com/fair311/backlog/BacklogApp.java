package com.fair311.backlog;

import com.fair311.CliArgs;
import com.fair311.Topics;
import com.fair311.model.Assignment;
import com.fair311.model.BacklogLogEntry;
import com.fair311.model.ComplaintEvent;
import com.fair311.model.DispatchRequest;
import com.fair311.model.NtaEquity;
import com.fair311.serde.JsonSerde;
import java.time.Duration;
import java.util.Map;
import java.util.Properties;
import java.util.concurrent.CountDownLatch;
import org.apache.kafka.common.serialization.Serdes;
import org.apache.kafka.streams.KafkaStreams;
import org.apache.kafka.streams.StreamsBuilder;
import org.apache.kafka.streams.StreamsConfig;
import org.apache.kafka.streams.Topology;
import org.apache.kafka.streams.kstream.Branched;
import org.apache.kafka.streams.kstream.Consumed;
import org.apache.kafka.streams.kstream.GlobalKTable;
import org.apache.kafka.streams.kstream.KStream;
import org.apache.kafka.streams.kstream.Materialized;
import org.apache.kafka.streams.kstream.Named;
import org.apache.kafka.streams.kstream.Produced;
import org.apache.kafka.streams.state.Stores;

/**
 * Kafka Streams application keeping per-NTA backlog state and emitting dispatch requests.
 *
 * <pre>
 * backlog --run-id R [--bootstrap localhost:9092] [--cycle-hours 4] [--state-dir DIR] [--reset]
 * </pre>
 * See docs/topology.md.
 */
public final class BacklogApp {
    public static final String BACKLOG_STORE = "backlog-store";
    public static final String EQUITY_STORE = "nta-equity-store";

    private BacklogApp() {}

    public static Topology buildTopology(String runId, Duration cycle) {
        StreamsBuilder builder = new StreamsBuilder();

        GlobalKTable<String, NtaEquity> equity = builder.globalTable(Topics.NTA_EQUITY,
                Consumed.with(Serdes.String(), JsonSerde.of(NtaEquity.class)), Materialized.as(EQUITY_STORE));

        builder.addStateStore(Stores.keyValueStoreBuilder(
                Stores.persistentKeyValueStore(BACKLOG_STORE), Serdes.String(), JsonSerde.of(NtaState.class)));

        Map<String, KStream<String, ComplaintEvent>> events = builder
                .stream(Topics.COMPLAINT_EVENTS, Consumed.with(Serdes.String(), JsonSerde.of(ComplaintEvent.class)))
                .split(Named.as("event-"))
                .branch((k, v) -> v.isReport(), Branched.as("report"))
                .defaultBranch(Branched.as("control"));

        KStream<String, BacklogInput> reports = events.get("event-report")
                .leftJoin(equity, (k, v) -> v.ntaCode(), BacklogInput::report);
        KStream<String, BacklogInput> control = events.get("event-control").mapValues(BacklogInput::control);
        KStream<String, BacklogInput> assignments = builder
                .stream(Topics.ASSIGNMENTS, Consumed.with(Serdes.String(), JsonSerde.of(Assignment.class)))
                .mapValues(BacklogInput::assigned);

        KStream<String, BacklogLogEntry> log = reports.merge(control).merge(assignments)
                .process(() -> new BacklogProcessor(runId, cycle), Named.as("backlog"), BACKLOG_STORE);

        log.to(Topics.BACKLOG_LOG, Produced.with(Serdes.String(), JsonSerde.of(BacklogLogEntry.class)));
        log.filter((k, v) -> v.type() == BacklogLogEntry.Type.SNAPSHOT)
                .mapValues(BacklogLogEntry::snapshot)
                .to(Topics.DISPATCH_REQUESTS, Produced.with(Serdes.String(), JsonSerde.of(DispatchRequest.class)));
        return builder.build();
    }

    public static Properties properties(String runId, String bootstrap, String stateDir) {
        Properties p = new Properties();
        p.put(StreamsConfig.APPLICATION_ID_CONFIG, "fair311-backlog-" + runId);
        p.put(StreamsConfig.BOOTSTRAP_SERVERS_CONFIG, bootstrap);
        p.put(StreamsConfig.STATE_DIR_CONFIG, stateDir);
        p.put(StreamsConfig.STATESTORE_CACHE_MAX_BYTES_CONFIG, 0);
        p.put(StreamsConfig.COMMIT_INTERVAL_MS_CONFIG, 100);
        p.put(StreamsConfig.producerPrefix("max.request.size"), 10 * 1024 * 1024);
        return p;
    }

    public static void run(String[] args) throws InterruptedException {
        CliArgs cli = new CliArgs(args);
        String runId = cli.get("run-id", "default");
        Duration cycle = Duration.ofHours(cli.getLong("cycle-hours", 4));
        Properties props = properties(runId, cli.get("bootstrap", "localhost:9092"),
                cli.get("state-dir", System.getProperty("java.io.tmpdir") + "/kafka-streams"));

        KafkaStreams streams = new KafkaStreams(buildTopology(runId, cycle), props);
        if (cli.flag("reset")) {
            streams.cleanUp(); // wipe local state stores for a fresh experiment run
        }
        CountDownLatch done = new CountDownLatch(1);
        Runtime.getRuntime().addShutdownHook(new Thread(() -> {
            streams.close(Duration.ofSeconds(10));
            done.countDown();
        }));
        streams.start();
        System.out.println("BacklogApp running, run_id=" + runId + ", cycle=" + cycle);
        done.await();
    }
}
