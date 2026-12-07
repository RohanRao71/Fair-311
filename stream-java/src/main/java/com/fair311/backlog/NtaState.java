package com.fair311.backlog;

import java.util.ArrayList;
import java.util.Iterator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Per-NTA state kept in the {@code backlog-store}. Mutable POJO so Jackson can (de)serialise it.
 *
 * <p>{@code open} is insertion-ordered by first report time, so iteration yields the oldest
 * open incident first.
 */
public final class NtaState {
    public String ntaCode;
    public Integer incomeQuartile;
    public Double renterHouseholds;
    public LinkedHashMap<String, OpenIncident> open = new LinkedHashMap<>();
    /** Report timestamps within the last 7 days of event time (pruned lazily). */
    public List<Long> arrivals = new ArrayList<>();

    public static final class OpenIncident {
        public long firstTsMs;
        public List<Long> reportTsMs = new ArrayList<>();

        public OpenIncident() {}

        OpenIncident(long ts) {
            this.firstTsMs = ts;
            this.reportTsMs.add(ts);
        }
    }

    public NtaState() {}

    public NtaState(String ntaCode) {
        this.ntaCode = ntaCode;
    }

    /** Record a report; repeat reports join the building's open incident. */
    public void addReport(String incidentKey, long tsMs) {
        OpenIncident inc = open.get(incidentKey);
        if (inc == null) {
            open.put(incidentKey, new OpenIncident(tsMs));
        } else {
            inc.reportTsMs.add(tsMs);
        }
        arrivals.add(tsMs);
    }

    /** Close up to {@code n} oldest open incidents; returns them (oldest first). */
    public List<Map.Entry<String, OpenIncident>> closeOldest(int n) {
        List<Map.Entry<String, OpenIncident>> closed = new ArrayList<>();
        Iterator<Map.Entry<String, OpenIncident>> it = open.entrySet().iterator();
        while (it.hasNext() && closed.size() < n) {
            Map.Entry<String, OpenIncident> e = it.next();
            closed.add(Map.entry(e.getKey(), e.getValue()));
            it.remove();
        }
        return closed;
    }

    public void pruneArrivals(long nowMs, long windowMs) {
        arrivals.removeIf(ts -> ts <= nowMs - windowMs);
    }

    public int openReports() {
        return open.values().stream().mapToInt(i -> i.reportTsMs.size()).sum();
    }
}
