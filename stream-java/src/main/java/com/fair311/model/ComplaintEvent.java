package com.fair311.model;

import com.fasterxml.jackson.annotation.JsonInclude;

/**
 * Value of {@code complaint-events}; see schemas/complaint-event.schema.json. Absent fields are
 * omitted rather than written as null (TICK/END carry only event_type and ts_ms).
 */
@JsonInclude(JsonInclude.Include.NON_NULL)
public record ComplaintEvent(
        EventType eventType,
        long tsMs,
        String uniqueKey,
        String ntaCode,
        String incidentKey,
        String borough,
        Double latitude,
        Double longitude) {

    public enum EventType { REPORT, TICK, END }

    public static final String TICK_KEY = "__tick__";

    public static ComplaintEvent tick(long tsMs) {
        return new ComplaintEvent(EventType.TICK, tsMs, null, null, null, null, null, null);
    }

    public static ComplaintEvent end(long tsMs) {
        return new ComplaintEvent(EventType.END, tsMs, null, null, null, null, null, null);
    }

    public boolean isReport() {
        return eventType == EventType.REPORT;
    }
}
