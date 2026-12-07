package com.fair311.replay;

import com.fair311.CliArgs;
import com.fair311.Topics;
import com.fair311.model.Assignment;
import com.fair311.model.ComplaintEvent;
import com.fair311.serde.JsonSerde;
import java.nio.file.Path;
import java.time.Duration;
import java.util.Comparator;
import java.util.List;
import java.util.Properties;
import java.util.UUID;
import org.apache.kafka.clients.consumer.ConsumerConfig;
import org.apache.kafka.clients.consumer.ConsumerRecord;
import org.apache.kafka.clients.consumer.KafkaConsumer;
import org.apache.kafka.clients.producer.KafkaProducer;
import org.apache.kafka.clients.producer.ProducerConfig;
import org.apache.kafka.clients.producer.ProducerRecord;
import org.apache.kafka.common.TopicPartition;
import org.apache.kafka.common.serialization.StringDeserializer;
import org.apache.kafka.common.serialization.StringSerializer;

/**
 * Replays complaints to {@code complaint-events} in {@code created_date} order, keyed by NTA,
 * with the Kafka record timestamp set to the event time.
 *
 * <pre>
 * replay FILE.jsonl --run-id R [--run-ids R1,R2] [--speedup 3600] [--cycle-hours 4] [--lockstep]
 *        [--lockstep-timeout-s 300] [--bootstrap localhost:9092]
 * </pre>
 *
 * <ul>
 *   <li>{@code --speedup S}: S simulated seconds per wall-clock second; 0 = as fast as possible.</li>
 *   <li>A TICK is published at every cycle boundary so Kafka Streams' event-time punctuator
 *       fires on schedule even when no complaints arrive.</li>
 *   <li>{@code --lockstep}: after each TICK, wait until the dispatch service has published the
 *       assignment for that cycle. This makes the closed loop deterministic: every snapshot
 *       sees all earlier assignments and no later complaints.</li>
 *   <li>{@code --run-ids R1,R2}: several closed loops (e.g. two policies side by side, each with
 *       its own BacklogApp) share one complaint stream; lockstep waits for every listed run.</li>
 * </ul>
 */
public final class ComplaintReplayer {
    private final KafkaProducer<String, ComplaintEvent> producer;
    private final KafkaConsumer<String, Assignment> assignments; // null unless lockstep
    private final String runId;
    private final java.util.Set<String> runIds;
    private final long cycleMs;
    private final double speedup;
    private final Duration lockstepTimeout;
    private final java.util.Map<String, Long> latestAssignedCycle = new java.util.HashMap<>();

    ComplaintReplayer(CliArgs cli) {
        String bootstrap = cli.get("bootstrap", "localhost:9092");
        this.runId = cli.get("run-id", "default");
        this.runIds = java.util.Set.of(cli.get("run-ids", runId).split(","));
        this.cycleMs = Duration.ofHours(cli.getLong("cycle-hours", 4)).toMillis();
        this.speedup = cli.getDouble("speedup", 0);
        this.lockstepTimeout = Duration.ofSeconds(cli.getLong("lockstep-timeout-s", 300));

        Properties p = new Properties();
        p.put(ProducerConfig.BOOTSTRAP_SERVERS_CONFIG, bootstrap);
        p.put(ProducerConfig.ACKS_CONFIG, "all");
        p.put(ProducerConfig.ENABLE_IDEMPOTENCE_CONFIG, true);
        p.put(ProducerConfig.LINGER_MS_CONFIG, 5);
        this.producer = new KafkaProducer<>(p, new StringSerializer(), JsonSerde.of(ComplaintEvent.class).serializer());

        if (cli.flag("lockstep")) {
            Properties c = new Properties();
            c.put(ConsumerConfig.BOOTSTRAP_SERVERS_CONFIG, bootstrap);
            c.put(ConsumerConfig.GROUP_ID_CONFIG, "fair311-replayer-" + runId + "-" + UUID.randomUUID());
            c.put(ConsumerConfig.ENABLE_AUTO_COMMIT_CONFIG, false);
            this.assignments = new KafkaConsumer<>(c, new StringDeserializer(),
                    JsonSerde.of(Assignment.class).deserializer());
            TopicPartition tp = new TopicPartition(Topics.ASSIGNMENTS, 0);
            assignments.assign(List.of(tp));
            assignments.seekToEnd(List.of(tp));
            assignments.position(tp); // force the lazy seek now, before any TICK is sent
        } else {
            this.assignments = null;
        }
    }

    public static void run(String[] args) throws Exception {
        CliArgs cli = new CliArgs(args);
        List<ComplaintEvent> events = JsonLines.read(Path.of(cli.positional(0)), ComplaintEvent.class).stream()
                .filter(ComplaintEvent::isReport)
                .sorted(Comparator.comparingLong(ComplaintEvent::tsMs)) // stable: ties keep file order
                .toList();
        if (events.isEmpty()) {
            System.err.println("no REPORT events in input");
            return;
        }
        ComplaintReplayer r = new ComplaintReplayer(cli);
        try {
            r.replay(events);
        } finally {
            r.close();
        }
    }

    void replay(List<ComplaintEvent> events) throws InterruptedException {
        long nextBoundary = Math.floorDiv(events.getFirst().tsMs(), cycleMs) * cycleMs;
        long prevTs = events.getFirst().tsMs();
        long sent = 0;
        long wallStart = System.currentTimeMillis();
        for (ComplaintEvent e : events) {
            while (e.tsMs() >= nextBoundary) {
                tick(nextBoundary);
                nextBoundary += cycleMs;
            }
            pace(e.tsMs() - prevTs);
            prevTs = e.tsMs();
            producer.send(new ProducerRecord<>(Topics.COMPLAINT_EVENTS, null, e.tsMs(), e.ntaCode(), e));
            if (++sent % 50_000 == 0) {
                System.out.printf("replayed %,d / %,d%n", sent, events.size());
            }
        }
        tick(nextBoundary); // final snapshot covering the last complaints
        long endTs = nextBoundary;
        producer.send(new ProducerRecord<>(Topics.COMPLAINT_EVENTS, null, endTs, ComplaintEvent.TICK_KEY,
                ComplaintEvent.end(endTs)));
        producer.flush();
        System.out.printf("replay done: %,d complaints in %.1fs%n", sent,
                (System.currentTimeMillis() - wallStart) / 1000.0);
    }

    private void tick(long boundary) throws InterruptedException {
        producer.send(new ProducerRecord<>(Topics.COMPLAINT_EVENTS, null, boundary, ComplaintEvent.TICK_KEY,
                ComplaintEvent.tick(boundary)));
        if (assignments != null) {
            producer.flush();
            awaitAssignment(boundary / cycleMs);
        }
    }

    private void awaitAssignment(long cycleId) throws InterruptedException {
        long deadline = System.currentTimeMillis() + lockstepTimeout.toMillis();
        while (!runIds.stream().allMatch(r -> latestAssignedCycle.getOrDefault(r, Long.MIN_VALUE) >= cycleId)) {
            if (System.currentTimeMillis() > deadline) {
                throw new IllegalStateException("timed out waiting for assignment of cycle " + cycleId);
            }
            for (ConsumerRecord<String, Assignment> rec : assignments.poll(Duration.ofMillis(200))) {
                Assignment a = rec.value();
                if (a != null && runIds.contains(a.runId())) {
                    latestAssignedCycle.merge(a.runId(), a.cycleId(), Math::max);
                }
            }
        }
    }

    private void pace(long eventGapMs) throws InterruptedException {
        if (speedup > 0 && eventGapMs > 0) {
            long sleep = (long) (eventGapMs / speedup);
            if (sleep > 0) {
                Thread.sleep(sleep);
            }
        }
    }

    private void close() {
        producer.close(Duration.ofSeconds(10));
        if (assignments != null) {
            assignments.close();
        }
    }
}
