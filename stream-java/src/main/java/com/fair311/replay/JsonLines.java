package com.fair311.replay;

import com.fair311.serde.Json;
import java.io.BufferedReader;
import java.io.IOException;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;

/** Reads newline-delimited JSON files written by the Python export step. */
public final class JsonLines {
    private JsonLines() {}

    public static <T> List<T> read(Path path, Class<T> type) throws IOException {
        try (BufferedReader r = Files.newBufferedReader(path, StandardCharsets.UTF_8)) {
            return r.lines()
                    .filter(line -> !line.isBlank())
                    .map(line -> {
                        try {
                            return Json.MAPPER.readValue(line, type);
                        } catch (IOException e) {
                            throw new UncheckedIOException("bad JSON line in " + path, e);
                        }
                    })
                    .toList();
        }
    }
}
