package com.fair311.model;

import com.fasterxml.jackson.annotation.JsonInclude;
import java.util.List;

/** Value of {@code backlog-log}: either a cycle SNAPSHOT or an incident RESOLUTION. */
@JsonInclude(JsonInclude.Include.NON_NULL)
public record BacklogLogEntry(
        Type type,
        String runId,
        long cycleId,
        long tsMs,
        DispatchRequest snapshot,
        String ntaCode,
        String incidentKey,
        List<Long> reportTsMs) {

    public enum Type { SNAPSHOT, RESOLUTION }

    public static BacklogLogEntry snapshot(DispatchRequest req) {
        return new BacklogLogEntry(Type.SNAPSHOT, req.runId(), req.cycleId(), req.cycleTsMs(), req,
                null, null, null);
    }

    public static BacklogLogEntry resolution(String runId, long cycleId, long tsMs, String ntaCode,
                                             String incidentKey, List<Long> reportTsMs) {
        return new BacklogLogEntry(Type.RESOLUTION, runId, cycleId, tsMs, null, ntaCode, incidentKey,
                List.copyOf(reportTsMs));
    }
}
