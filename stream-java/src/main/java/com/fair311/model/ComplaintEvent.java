package com.fair311.model;

/** Value of {@code complaint-events}; see docs/schemas.md. */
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
