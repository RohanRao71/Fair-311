package com.fair311;

/** Topic names; must match {@code stream.topics} in config.yaml and docs/schemas.md. */
public final class Topics {
    public static final String COMPLAINT_EVENTS = "complaint-events";
    public static final String NTA_EQUITY = "nta-equity";
    public static final String DISPATCH_REQUESTS = "dispatch-requests";
    public static final String ASSIGNMENTS = "assignments";
    public static final String BACKLOG_LOG = "backlog-log";

    private Topics() {}
}
