package com.fair311.replay;

import com.fair311.CliArgs;
import com.fair311.Topics;
import com.fair311.model.NtaEquity;
import com.fair311.serde.JsonSerde;
import java.nio.file.Path;
import java.util.List;
import java.util.Properties;
import org.apache.kafka.clients.producer.KafkaProducer;
import org.apache.kafka.clients.producer.ProducerConfig;
import org.apache.kafka.clients.producer.ProducerRecord;
import org.apache.kafka.common.serialization.StringSerializer;

/**
 * Publishes the NTA equity table to the compacted {@code nta-equity} topic, keyed by NTA code.
 *
 * <pre>seed data/processed/nta_equity.jsonl [--bootstrap localhost:9092]</pre>
 */
public final class EquitySeeder {
    private EquitySeeder() {}

    public static void run(String[] args) throws Exception {
        CliArgs cli = new CliArgs(args);
        List<NtaEquity> rows = JsonLines.read(Path.of(cli.positional(0)), NtaEquity.class);
        Properties p = new Properties();
        p.put(ProducerConfig.BOOTSTRAP_SERVERS_CONFIG, cli.get("bootstrap", "localhost:9092"));
        p.put(ProducerConfig.ACKS_CONFIG, "all");
        try (var producer = new KafkaProducer<>(p, new StringSerializer(),
                JsonSerde.of(NtaEquity.class).serializer())) {
            for (NtaEquity e : rows) {
                producer.send(new ProducerRecord<>(Topics.NTA_EQUITY, e.ntaCode(), e));
            }
            producer.flush();
        }
        System.out.printf("seeded %d NTAs to %s%n", rows.size(), Topics.NTA_EQUITY);
    }
}
