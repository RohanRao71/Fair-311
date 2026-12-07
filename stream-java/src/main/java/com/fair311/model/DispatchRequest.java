package com.fair311.model;

import java.util.List;

/** Value of {@code dispatch-requests}: the backlog snapshot at one cycle boundary. */
public record DispatchRequest(String runId, long cycleId, long cycleTsMs, List<NtaSnapshot> ntas) {}
