package com.fair311.model;

import java.util.List;

/** Value of {@code assignments}, produced by the Python dispatch service. */
public record Assignment(
        String runId,
        long cycleId,
        long cycleTsMs,
        String policy,
        String demandSource,
        Double epsilon,
        int capacity,
        String solverStatus,
        Double objective,
        List<Allocation> allocations) {

    public record Allocation(String ntaCode, int reactive, int proactive) {}
}
