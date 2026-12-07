package com.fair311.serde;

import com.fasterxml.jackson.databind.JsonNode;
import com.networknt.schema.JsonSchema;
import com.networknt.schema.JsonSchemaFactory;
import com.networknt.schema.SpecVersion;
import com.networknt.schema.ValidationMessage;
import java.io.IOException;
import java.io.UncheckedIOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Set;

/** Validates messages against the shared JSON Schemas in {@code <repo>/schemas} (also used by Python). */
public final class Schemas {
    public static final Path DIR = Path.of(System.getProperty("fair311.schemas", "../schemas"));
    private static final JsonSchemaFactory FACTORY = JsonSchemaFactory.getInstance(SpecVersion.VersionFlag.V202012);

    private Schemas() {}

    public static JsonNode load(String name) {
        try {
            return Json.MAPPER.readTree(Files.readString(DIR.resolve(name + ".schema.json")));
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }

    /** Validation errors of {@code json} against schema {@code name} (e.g. "assignment"); empty if valid. */
    public static Set<ValidationMessage> errors(String name, String json) {
        try {
            JsonSchema schema = FACTORY.getSchema(load(name));
            return schema.validate(Json.MAPPER.readTree(json));
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }
}
